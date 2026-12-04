# 05 — Architecture multi-établissements sécurisée

> Livrable 7. Exigences : PM §4 (isolation stricte à tous les niveaux), CDC §2 (compte unique, droits dans le périmètre de rattachement).

## 1. Modèle retenu : base partagée, schéma partagé, colonne discriminante

| Option | Isolation | Coût d'exploitation | Mutualisation inter-établissements | Verdict |
|---|---|---|---|---|
| Une base MariaDB par établissement | Très forte | Élevé (des centaines d'écoles = des centaines de bases à migrer et sauvegarder) | Difficile (bibliothèque ouverte, compte unique) | Rejetée |
| Un schéma par établissement | Forte | Élevé ; MariaDB ne distingue pas schéma et base | Difficile | Rejetée |
| **Base et schéma partagés + `etablissement_id` sur chaque table métier** | Forte si défense en profondeur | Faible | Naturelle | **Retenue** |

Justification : le compte unique multi-établissements (CDC §2), la bibliothèque ouverte (F-62) et les statistiques nationales exigent des données partagées. L'option retenue est la seule qui les permet simplement ; son risque (une requête oubliant le filtre) est traité par cinq barrières indépendantes.

**Option de repli [PROP]** : un établissement soumis à des exigences particulières (une université qui veut sa propre instance) peut recevoir un déploiement dédié du même code ; le modèle ne l'interdit pas.

## 2. Classes de données

| Classe | Exemples | Colonne `etablissement_id` |
|---|---|---|
| **Globale** | Pays, régions, types d'établissement, référentiels nationaux (programmes officiels), licences, fournisseurs IA, rôles et permissions système | Absente (ou NULL = national) |
| **Utilisateur** | Utilisateur, identifiants, 2FA, consentements personnels | Absente : un utilisateur appartient à N établissements via `appartenance_etablissement` |
| **Locale** (tenant) | Structures, documents, versions, partages, sessions de correction, copies, notes, commandes, journaux | **Obligatoire, NOT NULL, indexée en tête des index composites** |
| **Partagée** | Documents de la bibliothèque ouverte | Locale (propriétaire) + drapeau de diffusion et licence ; lecture inter-établissements autorisée par une règle explicite |

## 3. Les cinq barrières d'isolation

```mermaid
flowchart LR
    R[Requête HTTP] --> B1["① Contexte<br/>en-tête X-Etablissement<br/>vérifié contre les appartenances"]
    B1 --> B2["② Gestionnaire ORM<br/>TenantScopedManager<br/>filtre automatique, erreur si contexte absent"]
    B2 --> B3["③ Moteur d'autorisation<br/>authz.check — établissement de la ressource"]
    B3 --> B4["④ Contraintes MariaDB<br/>FK composites (etablissement_id, id)<br/>déclencheurs de cohérence"]
    B4 --> B5["⑤ Projections<br/>OpenSearch, MinIO, Redis, Celery<br/>préfixées et filtrées par établissement"]
    B5 --> T["Tests d'isolation automatisés<br/>sur MariaDB réelle"]
```

### ① Contexte d'établissement

- L'établissement actif est transmis dans l'en-tête `X-Etablissement` (UUID). Le middleware vérifie que l'utilisateur possède une `appartenance_etablissement` active ; sinon **403** et `EvenementSecurite`.
- Le changement de contexte (sélecteur d'établissement, EP-02) ne crée pas de session : il change l'en-tête. Le jeton d'accès contient la liste des établissements autorisés pour éviter une requête par appel, avec une durée de vie courte (10 min) pour qu'un retrait d'appartenance prenne effet rapidement.
- Le contexte est stocké dans une `contextvars.ContextVar`, propagée explicitement aux tâches Celery.

### ② Filtrage automatique par l'ORM

- Tous les modèles locaux héritent de `TenantScopedModel` (champ `etablissement` non nul, non modifiable après création).
- Le gestionnaire par défaut `objects` **filtre automatiquement** sur l'établissement actif et **lève une exception** si aucun contexte n'est défini. L'accès non filtré exige un gestionnaire explicite `all_tenants`, réservé aux tâches de plateforme et repéré par une règle d'analyse statique en CI.
- `save()` refuse d'enregistrer un objet dont l'établissement diffère du contexte.

### ③ Moteur d'autorisation

Voir architecture §5 : l'établissement de la ressource est le premier critère évalué. Les identifiants exposés par l'API sont des **UUID** (pas d'identifiants séquentiels devinables), ce qui limite les attaques par énumération (IDOR) sans les remplacer par le contrôle d'accès.

### ④ Contraintes au niveau de MariaDB

MariaDB ne propose pas de sécurité au niveau des lignes. Pour empêcher qu'une ligne d'un établissement référence une ligne d'un autre (erreur applicative, script SQL, import), on utilise des **clés étrangères composites** :

```sql
-- Chaque table locale expose une clé candidate (etablissement_id, id)
ALTER TABLE document ADD UNIQUE KEY uq_document_etab_id (etablissement_id, id);

-- Une version ne peut référencer qu'un document du même établissement
ALTER TABLE version_document
  ADD CONSTRAINT fk_version_document_meme_etab
  FOREIGN KEY (etablissement_id, document_id)
  REFERENCES document (etablissement_id, id);
```

Django ne gère pas nativement les clés étrangères composites : elles sont ajoutées par des migrations `RunSQL` réversibles, en plus de la FK simple gérée par l'ORM. Elles sont appliquées sur les chaînes les plus sensibles : document → version → fichier ; session de correction → copie → note → point ; commande → ligne → transaction. Une requête de contrôle quotidienne vérifie les autres associations.

Le compte applicatif MariaDB n'a que les privilèges `SELECT, INSERT, UPDATE, DELETE, EXECUTE` sur la base applicative ; les migrations utilisent un compte distinct (PM §16).

### ⑤ Projections et services

| Composant | Mesure |
|---|---|
| **OpenSearch** | Champ `etablissement_id` + `acl_lecture` sur chaque document indexé ; filtre ajouté côté serveur à **toute** requête (le client ne construit jamais la requête OpenSearch) ; facettes calculées après filtrage |
| **Stockage objet** | Clés préfixées `t/{uuid_etablissement}/` ; URL présignées générées après autorisation, 60 s ; aucune politique de bucket publique |
| **Redis** | Clés préfixées `t:{uuid}:` ; cache des permissions avec durée courte et invalidation sur événement |
| **Celery** | Chaque message porte `etablissement_id` et `utilisateur_id` ; le worker restaure le contexte et réévalue l'autorisation |
| **Mobile / PWA** | Base locale partitionnée par établissement ; purge à la déconnexion ou au retrait d'appartenance ; documents confidentiels jamais stockés |
| **Journaux** | Chaque entrée porte l'établissement ; un administrateur d'établissement ne voit que les siens |

## 4. Mutualisation contrôlée

| Mécanisme | Règle |
|---|---|
| Bibliothèque ouverte (F-62) | L'auteur propose, l'établissement autorise selon sa politique de partage ; licence obligatoire ; les autres établissements lisent, ne modifient pas ; une **copie** (« réutiliser ») crée un nouveau document local lié à l'original |
| Référentiels nationaux | Gérés par l'administrateur plateforme ; un établissement peut les **étendre** (chapitres, compétences locales) sans les modifier |
| Enseignant vacataire | Une appartenance par établissement ; ses documents appartiennent à l'établissement dans le contexte duquel ils ont été créés ; le partage entre ses deux établissements passe par la bibliothèque ouverte ou un partage explicite autorisé par les deux politiques (AMB-04) |

## 5. Paramétrage par établissement

Table `parametre_institutionnel` (clé/valeur typée, avec valeur par défaut de la plateforme) : taille maximale des fichiers, délais de validation, nombre de pages d'aperçu, durées de conservation des copies, seuil d'arbitrage, délai de révision, politique de partage par défaut, politique de transfert vers l'IA, langue par défaut, devise, logo, couleurs, circuits de validation (tables dédiées).

## 6. Tests d'isolation (extraits du plan de tests)

- Pour **chaque** endpoint de liste et de détail : un utilisateur de l'établissement A n'obtient jamais une ressource de B (test paramétré, généré à partir du schéma OpenAPI).
- Une requête ORM sans contexte lève une exception.
- Une insertion SQL directe d'une version liée à un document d'un autre établissement échoue (FK composite).
- La recherche par un mot présent uniquement dans un document de B renvoie zéro résultat et zéro facette pour A.
- Une URL présignée générée pour A expire en 60 s et ne donne accès qu'à l'objet visé.
- Une tâche Celery forgée avec un `etablissement_id` incohérent est rejetée.
