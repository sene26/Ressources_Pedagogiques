# 07 — Modèle de données : MCD, MLD et choix du modèle physique MariaDB

> Livrables 10 (première version du MCD) et 11 (proposition de modèle physique MariaDB).
> - Modèle physique : `documentation/database/mpd/00_base.sql` à `06_declencheurs_vues.sql` (**103 tables**, 227 clés étrangères, 11 déclencheurs, 4 vues).
> - Dictionnaire : `08-dictionnaire-donnees.md`, généré depuis le SQL.
> - **Statut** : vérifié statiquement (cohérence des tables, colonnes, clés étrangères, index et ordre de création, par `scripts/verifier_modele_sql.py`) ; **pas encore exécuté sur un serveur MariaDB** — aucun serveur n'était disponible dans l'environnement de conception. L'exécution sur MariaDB 11.8 est la première tâche du sprint 1.

## 1. Affinage de la liste d'entités du prompt maître

Le PM §9 propose une liste « à affiner ». Les écarts sont les suivants :

| Entité du PM | Décision | Justification |
|---|---|---|
| Metadonnee | **Colonnes de `document`** + `metadonnees_ext` (JSON) | Les 17 champs de l'annexe 9.1 sont fixes et presque tous obligatoires : des colonnes typées permettent NOT NULL, FK et index. Le JSON accueille les compléments LOM sans modifier le schéma |
| Archive | **Statut `ARCHIVE` + table `cloture_annee`** | Archiver, c'est figer, pas copier ; une table « archive » dupliquerait les documents |
| SujetEvaluation | **`evaluation.document_sujet_id` / `document_corrige_id`** | Le sujet est un document (versionné, validé, verrouillé) : une entité séparée dupliquerait le cycle de vie |
| AffectationCorrecteur + Correction | **Fusionnées dans `correction`** | Relation 1-1 : l'affectation est le début de la correction |
| Restitution | **Colonnes de `session_correction`** | Une restitution par session, sans attribut propre |
| Catalogue | **`entree_catalogue`** | Une entrée par document commercialisable, porteuse du consentement de l'auteur |
| RetourPedagogique | **`proposition_ia` (nature = RETOUR)** | Un retour généré est une proposition soumise à validation humaine, comme une note |
| TransitionWorkflow | **Codée dans la machine à états** (service `workflows`) + table `etape_workflow` | Les 7 statuts et leurs transitions sont fixés par le CDC §5 ; ce qui varie par établissement, ce sont les **étapes** et les **valideurs**. Une table de transitions libres permettrait de contourner RG-14 |
| Transaction | **`transaction_paiement`** | `transaction` est un mot réservé SQL |
| — (ajouts) | `cible_pedagogique`, `groupe_apprenants`, `serie`, `designation_valideur`, `acces_nominatif`, `lot_numerisation`, `autorisation_modification_note`, `autorisation_fournisseur_ia`, `outbox_evenement`, `signalement`, `type_document`, `fournisseur_paiement` | Nécessaires aux exigences F-60 (groupes), F-70, F-101, RG-30, PM §7.5, synchronisation OpenSearch, CDC §8.5 |

### Le supertype `cible_pedagogique`

Une publication, une affectation d'enseignant, un rattachement d'apprenant ou une évaluation visent indifféremment une classe, un groupe, une filière, une formation, une UE ou un EC. Un lien polymorphe `(type, id)` ne permet aucune clé étrangère. Le modèle utilise donc un **supertype** : chaque classe, groupe, filière, formation, UE et EC possède une ligne `cible_pedagogique` (relation 1-1 garantie par `UNIQUE (cible_id)`), et toutes les références pointent vers ce supertype avec une vraie clé étrangère, composite avec l'établissement.

### Statut porté par le document, versions séparées

Le document porte le statut du cycle de vie ; il référence deux versions : `version_courante_id` (travail) et `version_publiee_id` (ce que voient les destinataires). Ainsi, préparer une nouvelle version d'un document publié (RP-03) ne retire pas la version publiée aux apprenants pendant la revalidation. Les validations et publications référencent **la version**, pas le document : on sait toujours exactement quel contenu a été validé et diffusé.

## 2. Modèle conceptuel de données (MCD)

Notation : `||` exactement un, `o|` zéro ou un, `}o` zéro ou plusieurs, `}|` un ou plusieurs.

### 2.1 Structures et habilitations

```mermaid
erDiagram
    PAYS ||--o{ REGION : contient
    REGION ||--o{ ETABLISSEMENT : situe
    TYPE_ETABLISSEMENT ||--o{ ETABLISSEMENT : type
    ETABLISSEMENT ||--o{ ANNEE_ACADEMIQUE : organise
    ETABLISSEMENT ||--o{ CYCLE : comprend
    CYCLE ||--|{ NIVEAU : comprend
    NIVEAU ||--o{ CLASSE : regroupe
    ETABLISSEMENT ||--o{ DEPARTEMENT : comprend
    DEPARTEMENT ||--o{ FILIERE : porte
    FILIERE ||--o{ FORMATION : offre
    FORMATION ||--|{ SEMESTRE : decoupe
    SEMESTRE ||--o{ UNITE_ENSEIGNEMENT : contient
    UNITE_ENSEIGNEMENT ||--|{ ELEMENT_CONSTITUTIF : contient
    CIBLE_PEDAGOGIQUE ||--o| CLASSE : specialise
    CIBLE_PEDAGOGIQUE ||--o| UNITE_ENSEIGNEMENT : specialise
    CIBLE_PEDAGOGIQUE ||--o| ELEMENT_CONSTITUTIF : specialise
    CIBLE_PEDAGOGIQUE ||--o| GROUPE_APPRENANTS : specialise
    REFERENTIEL_PEDAGOGIQUE ||--o{ DISCIPLINE : definit
    REFERENTIEL_PEDAGOGIQUE ||--o{ COMPETENCE : definit
    DISCIPLINE ||--o{ CHAPITRE : structure
    CHAPITRE }o--o{ COMPETENCE : vise
    UTILISATEUR ||--o{ APPARTENANCE_ETABLISSEMENT : possede
    ETABLISSEMENT ||--o{ APPARTENANCE_ETABLISSEMENT : accueille
    UTILISATEUR ||--o{ AFFECTATION_ROLE : recoit
    ROLE ||--o{ AFFECTATION_ROLE : attribue
    ROLE }o--o{ PERMISSION : accorde
    UTILISATEUR ||--o{ AFFECTATION_ENSEIGNANT : enseigne
    CIBLE_PEDAGOGIQUE ||--o{ AFFECTATION_ENSEIGNANT : concerne
    UTILISATEUR ||--o{ RATTACHEMENT_APPRENANT : suit
    CIBLE_PEDAGOGIQUE ||--o{ RATTACHEMENT_APPRENANT : inscrit
    UTILISATEUR ||--o{ RATTACHEMENT_PARENT : parent_de
    UTILISATEUR ||--o{ CONSENTEMENT : concerne
```

### 2.2 Documents et workflow

```mermaid
erDiagram
    TYPE_DOCUMENT ||--o{ MODELE_DOCUMENT : decline
    TYPE_DOCUMENT ||--o{ DOCUMENT : type
    MODELE_DOCUMENT o|--o{ DOCUMENT : instancie
    ETABLISSEMENT ||--o{ DOCUMENT : possede
    ANNEE_ACADEMIQUE ||--o{ DOCUMENT : date
    DISCIPLINE ||--o{ DOCUMENT : classe
    CIBLE_PEDAGOGIQUE o|--o{ DOCUMENT : rattache
    LICENCE ||--o{ DOCUMENT : licencie
    DOCUMENT }o--|{ CHAPITRE : couvre
    DOCUMENT }o--o{ COMPETENCE : vise
    DOCUMENT }o--o{ MOT_CLE : indexe
    DOCUMENT ||--|{ AUTEUR_DOCUMENT : ecrit_par
    UTILISATEUR ||--o{ AUTEUR_DOCUMENT : est
    DOCUMENT ||--|{ VERSION_DOCUMENT : versionne
    VERSION_DOCUMENT }o--o{ FICHIER : joint
    TYPE_DOCUMENT ||--o{ WORKFLOW : regit
    WORKFLOW ||--|{ ETAPE_WORKFLOW : enchaine
    ETAPE_WORKFLOW ||--o{ DESIGNATION_VALIDEUR : designe
    VERSION_DOCUMENT ||--o{ VALIDATION : examinee
    ETAPE_WORKFLOW ||--o{ VALIDATION : instancie
    VALIDATION ||--o{ COMMENTAIRE_VALIDATION : porte
    DOCUMENT ||--|{ HISTORIQUE_STATUT : trace
    DOCUMENT ||--o{ PARTAGE : partage
    VERSION_DOCUMENT ||--o{ PUBLICATION : diffusee
    CIBLE_PEDAGOGIQUE o|--o{ PUBLICATION : destinataire
    DOCUMENT ||--o{ ACCES_NOMINATIF : protege
    DOCUMENT ||--o{ CONSULTATION : consulte
    DOCUMENT ||--o{ SIGNALEMENT : signale
```

### 2.3 Évaluations et correction

```mermaid
erDiagram
    CIBLE_PEDAGOGIQUE ||--o{ EVALUATION : evaluee
    EVALUATION o|--o| DOCUMENT : sujet
    EVALUATION ||--|| BAREME : note_selon
    BAREME ||--|{ CRITERE_EVALUATION : detaille
    BANQUE_QUESTION ||--o{ QUESTION : contient
    EVALUATION }o--o{ QUESTION : tire
    EVALUATION ||--|{ SESSION_CORRECTION : corrigee_dans
    SESSION_CORRECTION ||--o{ LOT_NUMERISATION : recoit
    SESSION_CORRECTION ||--o{ COPIE : collecte
    UTILISATEUR ||--o{ COPIE : depose
    COPIE ||--o| ANONYMAT : masque
    COPIE ||--|{ CORRECTION : corrigee_par
    UTILISATEUR ||--o{ CORRECTION : corrige
    CORRECTION ||--o{ ANNOTATION : annote
    CORRECTION ||--o{ POINT_QUESTION : attribue
    CRITERE_EVALUATION ||--o{ POINT_QUESTION : mesure
    COPIE ||--o| NOTE : obtient
    COPIE ||--o| ARBITRAGE : arbitree
    NOTE ||--o{ DEMANDE_REVISION : contestee
    NOTE ||--o{ AUTORISATION_MODIFICATION_NOTE : deverrouillee
    TRAITEMENT_IA ||--o{ PROPOSITION_IA : produit
    PROPOSITION_IA ||--o| VALIDATION_HUMAINE : decidee
    VALIDATION_HUMAINE o|--o{ POINT_QUESTION : justifie
    TRAITEMENT_IA ||--o| RAPPORT_SIMILITUDE : produit
    COPIE ||--o{ RAPPORT_SIMILITUDE : analysee
```

### 2.4 Gestion financière

```mermaid
erDiagram
    DOCUMENT ||--o| ENTREE_CATALOGUE : commercialise
    AUTEUR_DOCUMENT o|--o{ ENTREE_CATALOGUE : consent
    ENTREE_CATALOGUE ||--|{ TARIF : tarifee
    PACK }o--|{ ENTREE_CATALOGUE : regroupe
    UTILISATEUR ||--o{ COMMANDE : passe
    COMMANDE ||--|{ LIGNE_COMMANDE : contient
    ENTREE_CATALOGUE o|--o{ LIGNE_COMMANDE : vendue
    PACK o|--o{ LIGNE_COMMANDE : vendu
    COMMANDE ||--o{ TRANSACTION_PAIEMENT : reglee_par
    FOURNISSEUR_PAIEMENT ||--o{ TRANSACTION_PAIEMENT : traite
    FOURNISSEUR_PAIEMENT ||--|{ MOYEN_PAIEMENT : offre
    TRANSACTION_PAIEMENT ||--o{ CONFIRMATION_PAIEMENT : notifiee
    COMMANDE ||--o| RECU : justifiee
    TRANSACTION_PAIEMENT ||--o{ REMBOURSEMENT : remboursee
    LIGNE_COMMANDE ||--o| DROIT_TELECHARGEMENT : ouvre
    DROIT_TELECHARGEMENT ||--o{ HISTORIQUE_TELECHARGEMENT : utilise
```

## 3. Modèle logique de données (MLD — extrait des relations centrales)

Notation : **clé primaire** soulignée par `PK`, clés étrangères `#`.

```text
ETABLISSEMENT (id PK, uuid, #type_etablissement_id, #region_id, nom, sigle, code_officiel, langue_defaut, fuseau_horaire, devise, theme, actif)
UTILISATEUR (id PK, uuid, email, telephone, nom, prenoms, date_naissance, langue, password, totp_actif, is_active, is_platform_admin)
APPARTENANCE_ETABLISSEMENT (id PK, #utilisateur_id, #etablissement_id, statut, date_debut, date_fin)            UNIQUE(utilisateur_id, etablissement_id)
AFFECTATION_ROLE (id PK, #etablissement_id, #utilisateur_id, #role_id, type_perimetre, perimetre_id, date_debut, date_fin)
CIBLE_PEDAGOGIQUE (id PK, #etablissement_id, type_cible, libelle, #annee_id)                                   UNIQUE(etablissement_id, id)
CLASSE (id PK, #etablissement_id, #(etablissement_id, cible_id), #(etablissement_id, annee_id), #niveau_id, #serie_id, libelle)
DOCUMENT (id PK, uuid, #etablissement_id, #type_document_id, #modele_id, #(etablissement_id, annee_id), #niveau_id,
          #(etablissement_id, cible_id), #discipline_id, #licence_id, #origine_id, titre, statut, confidentialite, personnel,
          langue, duree_minutes, prerequis, metadonnees_ext, #version_courante_id, #version_publiee_id, date_epreuve, #cree_par_id)
VERSION_DOCUMENT (id PK, #(etablissement_id, document_id), numero_majeur, numero_mineur, contenu, empreinte_sha256, figee, #origine_version_id, revision, #auteur_id)
VALIDATION (id PK, #(etablissement_id, version_id), #etape_id, #valideur_id, decision, commentaire, echeance, decide_le, signature)
PUBLICATION (id PK, #(etablissement_id, document_id), #(etablissement_id, version_id), portee, #(etablissement_id, cible_id), obligatoire, date_publication, statut)
EVALUATION (id PK, #etablissement_id, #(etablissement_id, cible_id), #(etablissement_id, annee_id), type_evaluation, mode_notation, #document_sujet_id, #document_corrige_id, date_epreuve)
SESSION_CORRECTION (id PK, #(etablissement_id, evaluation_id), statut, anonyme, double_correction, seuil_arbitrage, date_limite_depot, date_restitution, deliberation_le, #president_jury_id)
COPIE (id PK, #(etablissement_id, session_id), #apprenant_id, statut, #fichier_original_id, #fichier_annote_id, depose_le, recu_le)  UNIQUE(session_id, apprenant_id)
CORRECTION (id PK, #(etablissement_id, copie_id), #correcteur_id, rang, role_correction, statut, total)
POINT_QUESTION (id PK, #(etablissement_id, correction_id), #critere_id, points, maitrise, origine, #validation_humaine_id)   UNIQUE(correction_id, critere_id)
NOTE (id PK, #(etablissement_id, copie_id), valeur, source, verrouillee, verrouillee_le, #autorisation_courante_id)        UNIQUE(copie_id)
COMMANDE (id PK, uuid, #etablissement_id, #acheteur_id, #beneficiaire_id, reference, statut, montant_total, devise, cle_idempotence)
TRANSACTION_PAIEMENT (id PK, #(etablissement_id, commande_id), #fournisseur_id, #moyen_id, reference_externe, montant, devise, statut, cle_idempotence)  UNIQUE(fournisseur_id, reference_externe)
DROIT_TELECHARGEMENT (id PK, #(etablissement_id, ligne_commande_id), #transaction_id, #beneficiaire_id, #(etablissement_id, document_id), jeton_hash, max_telechargements, nb_telechargements, expire_le)
```

Toutes les relations sont en **3e forme normale**, avec trois dénormalisations assumées : `cible_pedagogique.libelle` (affichage), `note.valeur` (agrégat des points, recalculé par le service et contrôlé par un test de cohérence), `commande.montant_total` (figé à la validation pour des raisons comptables).

## 4. Choix du modèle physique MariaDB

| Sujet | Choix | Raison |
|---|---|---|
| Moteur, encodage | InnoDB, `utf8mb4`, `utf8mb4_unicode_520_ci` | Transactions, FK ; arabe et caractères pulaar/wolof |
| Identifiants | `BIGINT UNSIGNED` interne + `UUID` natif exposé | Jointures rapides ; pas d'identifiant devinable dans l'API |
| Isolation multi-tenant | `etablissement_id` NOT NULL + **FK composites** `(etablissement_id, x_id)` sur les chaînes sensibles | Remplace la RLS de PostgreSQL ; voir `architecture/05-multi-etablissements.md` |
| Énumérations | `VARCHAR` + `CHECK` | Identique à ce que produisent les `choices` + `CheckConstraint` de Django : migrations et SQL restent cohérents |
| JSON | type `JSON` (alias LONGTEXT) + `CHECK (JSON_VALID(...))` | Comportement du `JSONField` Django sur MariaDB |
| Montants | `DECIMAL(14,2)` + devise | Jamais de FLOAT (PM M10) |
| Invariants complexes | 11 déclencheurs (`SIGNAL SQLSTATE '45000'`) | Version figée, archive, publication sans validation, invendabilité, droit sans paiement, plafond du barème, note verrouillée, journal en ajout seul |
| Historique | Jamais de `ON DELETE CASCADE` sur versions, validations, notes, transactions, journaux | RG-15, traçabilité |
| Concurrence | `SELECT … FOR UPDATE` sur document, validation, transaction ; verrou optimiste (`revision`) sur l'édition ; `SKIP LOCKED` pour l'outbox ; isolation `READ COMMITTED` côté Django (recommandée pour MariaDB) | Pas de double décision de validation, pas de double traitement de paiement |
| Index | Index composites commençant par `etablissement_id` pour toutes les listes filtrées ; index d'échéance pour les tâches planifiées | Requêtes de tableau de bord et de liste en O(log n) par établissement |
| Volumétrie | `journal_audit`, `consultation`, `historique_telechargement` : purge / archivage par lots selon les durées de conservation ; partitionnement par date envisageable (incompatible avec les FK InnoDB, d'où l'absence de FK sur `journal_audit`) | Croissance rapide |
| Recherche | **Pas d'index FULLTEXT MariaDB** pour la recherche principale (OpenSearch) ; `fichier.texte_extrait` reste la source de réindexation | PM §3.4 |
| Comptes | `migrateur` (DDL) distinct de `application` (`SELECT, INSERT, UPDATE, DELETE, EXECUTE`), `sauvegarde` (privilèges requis par `mariadb-backup` : `RELOAD, PROCESS, LOCK TABLES, BINLOG MONITOR`), `lecture_statistiques` (vues) | PM §16, moindre privilège |
| Sauvegarde | `mariadb-backup` complet quotidien + binlogs (restauration à un instant donné), chiffrement, rétention 30 jours, copie hors site, test de restauration automatisé | ENF-05 |

### Cohérence avec Django

- Les modèles Django sont la référence d'évolution du schéma à partir du sprint 1 (PM §9).
- Ce qui n'est pas exprimable par l'ORM (FK composites, déclencheurs, vues, privilèges) est ajouté par des migrations `RunSQL` **réversibles**, regroupées dans une application `core` dédiée par domaine.
- Un test CI compare le schéma obtenu après `migrate` (lu dans `information_schema`) à la liste des tables, colonnes, contraintes et déclencheurs attendus.
