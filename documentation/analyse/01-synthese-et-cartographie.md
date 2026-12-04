# 01 — Synthèse du projet et cartographie des onze modules

> Livrables 1 et 2 de la phase d'analyse.
> Document de référence : *Cahier des charges — Plateforme de création et de gestion des documents pédagogiques (du primaire à l'université)*, version du 4 décembre 2026 (ci-après **CDC**).
> Document de cadrage complémentaire : *Prompt maître* (ci-après **PM**).
>
> Convention utilisée dans tout le dossier :
> - **[CDC §x]** : exigence ou règle issue du cahier des charges ;
> - **[PM §x]** : ajout ou précision apportée par le prompt maître ;
> - **[PROP]** : proposition de l'équipe de conception, à valider.

---

## 1. Synthèse de la compréhension du projet

### 1.1 Le problème à résoudre [CDC §1.1, §1.2]

Les documents pédagogiques sont aujourd'hui produits sur des postes individuels et circulent par clé USB, e-mail ou WhatsApp. Les conséquences sont connues : doublons, versions contradictoires, pertes lors des mutations, faible réutilisation, absence de circuit de validation formel et confidentialité insuffisante des sujets d'examen. L'accès aux ressources est difficile dans les zones à faible connectivité.

### 1.2 La réponse attendue

Un **système d'information pédagogique unique**, multi-établissements, qui couvre le cycle de vie complet d'un document pédagogique :

```
Créer / importer → Classer → Valider → Publier / partager → (Vendre) → Archiver → Reconduire
```

et, pour les évaluations, un second cycle :

```
Concevoir le sujet → Verrouiller → Faire passer l'épreuve → Collecter les copies → Anonymiser
→ Corriger (avec assistance IA facultative) → Arbitrer → Restituer → Transmettre les notes
```

### 1.3 Périmètre

| Dimension | Contenu | Source |
|---|---|---|
| Niveaux | Primaire (CI–CM2), moyen (6e–3e), secondaire (2nde–Terminale, séries générales et techniques), supérieur (Licence, Master, Doctorat — UE, EC, crédits ECTS) | CDC §1.4 |
| Extension | Formation professionnelle par référentiels paramétrables | PM §2 |
| Profils | 9 profils (voir §2.3 ci-dessous) | CDC §2 |
| Modules | 11 modules, 60 exigences numérotées F-01 à F-116 | CDC §4 |
| Clients | Application web (PWA), application mobile Android (Flutter), LMS externes (LTI) | CDC §7, PM §3 |
| Pays | Sénégal en premier, paramétrable pour d'autres systèmes éducatifs | PM §2 |

**Hors périmètre V1** [CDC §1.4] : gestion de la scolarité (inscriptions, emplois du temps) et saisie des notes, à relier par API aux systèmes existants. Ce point est en tension avec le module 11 : voir l'ambiguïté **AMB-01** dans `documentation/gestion-projet/13-ambiguites.md`.

### 1.4 Les chiffres clés du cahier des charges

| Indicateur | Valeur |
|---|---|
| Exigences fonctionnelles numérotées | **60** (la numérotation F-01 → F-116 comporte des trous volontaires par module) |
| Priorité **M** (indispensable en V1) | **26** |
| Priorité **S** (souhaitable en V1) | **28** |
| Priorité **C** (version ultérieure) | **6** |
| Statuts du cycle de vie d'un document | 7 |
| Exigences non fonctionnelles | 13 domaines (CDC §6) |
| Durée indicative du projet | ≈ 9 mois + 12 mois de garantie (CDC §8.2) |
| Cible de charge | 10 000 utilisateurs simultanés en période d'examens |
| Disponibilité | 99,5 % hors maintenance programmée |

### 1.5 Ce que le prompt maître ajoute au cahier des charges

Le PM ne retire rien au CDC ; il précise et étend. Les ajouts structurants sont :

| Ajout | Nature | Impact |
|---|---|---|
| MariaDB remplace PostgreSQL | Choix technique imposé (le CDC §7.1 est indicatif) | Pas de RLS ni de types PostgreSQL : l'isolation multi-tenant repose sur l'applicatif + contraintes MariaDB (voir architecture) |
| Pile imposée : React/TS/Vite, Django/DRF, Celery, Redis, MinIO, OpenSearch, Flutter | Choix techniques | Conforme aux options proposées par le CDC |
| Architecture **multi-tenant** explicite | Précision | Le CDC parle de « périmètre de rattachement » ; le PM exige une isolation stricte à tous les niveaux (API, base, fichiers, recherche, cache, tâches) |
| Gouvernance de l'IA détaillée (§7.5) | Extension | Reprend et étend les règles du CDC §4.11 |
| Analyse pédagogique et remédiation (§7.4) | Extension | Couvre F-115, F-116 et en partie F-42 (recommandations) |
| Fonctions détaillées par module (listes PM §6) | Précisions | Plusieurs éléments ont une priorité C ou S dans le CDC : la priorité du CDC est conservée (voir traçabilité) |
| Règles de paiement supplémentaires : idempotence, montants sans flottants, notifications authentifiées | Exigences de qualité | Intégrées au modèle physique |
| 2FA pour le gestionnaire financier | Déjà dans le CDC §6 (« Sécurité des paiements ») | Conforme |
| Exigences de livraison (PROJECT_STATUS, traçabilité, CHANGELOG) | Gestion de projet | Fichiers créés à la racine |

### 1.6 Lecture critique : trois constats qui orientent la conception

1. **Le cœur de la V1 est documentaire et évaluatif, pas commercial.** Les 26 exigences M couvrent les structures, l'éditeur, l'import, les métadonnées, la recherche, les versions, la validation, la publication, l'espace confidentiel, l'archivage et le noyau de la correction (F-100 à F-104, F-109, F-111). **Aucune exigence de paiement n'est en M** (F-90 à F-99 sont S ou C) et **aucune fonction d'IA n'est en M** (F-15 est C ; F-112 à F-116 sont S). Le plan de sprints respecte cet ordre.
2. **La sécurité des sujets d'examen est le risque n°1 du projet** (CDC §8.5 : « fuite de sujets d'examen »). Elle concerne la base, les fichiers, l'index de recherche, les caches, l'application mobile et l'administration technique. Elle est traitée comme une contrainte transversale, pas comme un module isolé.
3. **Le périmètre total dépasse nettement l'enveloppe de 14 semaines de développement prévue au CDC §8.2.** Avec le socle de sécurité qu'elles supposent, les 26 exigences M demandent environ 10 sprints à une équipe de 4 développeurs (7 sprints avec 6 développeurs en deux pistes) ; les 28 exigences S demandent environ 9 sprints supplémentaires. Le plan de sprints (fichier 11) le détaille et propose un arbitrage (décision D-04).

---

## 2. Cartographie des onze modules fonctionnels

### 2.1 Vue d'ensemble

```mermaid
flowchart TB
    subgraph SOCLE["Socle transverse"]
        M1["M1 — Utilisateurs & structures<br/>F-01…F-05"]
        SEC["Sécurité, audit, multi-tenant<br/>(CDC §6, PM §4, §12)"]
        NOTIF["Notifications<br/>F-52"]
    end
    subgraph DOC["Chaîne documentaire"]
        M2["M2 — Création<br/>F-10…F-15"]
        M3["M3 — Import & numérisation<br/>F-20…F-22"]
        M4["M4 — Classement & métadonnées<br/>F-30…F-32"]
        M5["M5 — Recherche & consultation<br/>F-40…F-42"]
        M6["M6 — Versions & validation<br/>F-50…F-52"]
        M7["M7 — Partage & diffusion<br/>F-60…F-63"]
        M9["M9 — Archivage & statistiques<br/>F-80…F-82"]
    end
    subgraph EVAL["Chaîne évaluative"]
        M8["M8 — Sécurisation des évaluations<br/>F-70…F-72"]
        M11["M11 — Correction des copies<br/>F-100…F-116"]
    end
    subgraph COM["Chaîne commerciale"]
        M10["M10 — Paiement & téléchargement payant<br/>F-90…F-99"]
    end
    IA["Couche IA transverse<br/>F-15, F-22, F-42, F-105, F-108, F-112…F-116"]

    M1 --> M2 & M3 & M8 & M11 & M10
    M2 --> M4
    M3 --> M4
    M4 --> M5
    M4 --> M6
    M6 --> M7
    M6 --> M8
    M7 --> M10
    M7 --> M9
    M8 --> M11
    M11 --> M9
    M10 --> M9
    IA -.-> M2 & M3 & M5 & M11
    SEC -.-> M5 & M7 & M8 & M10 & M11
    M6 --> NOTIF
```

### 2.2 Fiche synthétique par module

| # | Module | Exigences (priorité) | Finalité | Entités principales | Dépendances | Point de vigilance |
|---|---|---|---|---|---|---|
| 1 | Utilisateurs & structures | F-01 M, F-02 M, F-03 M, F-04 S, F-05 M | Référentiel institutionnel et pédagogique, comptes, rôles, affectations | Pays, Région, Etablissement, Cycle, Niveau, Classe, Filière, Département, UE, EC, Discipline, Chapitre, Compétence, Utilisateur, AffectationRole | Aucune (socle) | Ne pas reconstruire un logiciel de scolarité (PM §6, module 1) |
| 2 | Création de documents | F-10 M, F-11 M, F-12 M, F-13 S, F-14 S, F-15 C | Éditeur riche, modèles, entêtes, banque de questions, co-édition | Document, ModeleDocument, VersionDocument, Question, BanqueQuestion | M1, M4 | Format de stockage du contenu (JSON Tiptap) et rendu PDF fidèle |
| 3 | Import & numérisation | F-20 M, F-21 M, F-22 S | Téléversement, aperçu, OCR | Fichier, TraitementFichier | M1, MinIO | Analyse antivirus, conversion pour aperçu, reprise des envois |
| 4 | Classement & métadonnées | F-30 M, F-31 M, F-32 S | Rattachement au référentiel, métadonnées Dublin Core / LOM | Metadonnee (champs du Document), MotCle, Licence, Taxonomie | M1 | Annexe 9.1 : 14 champs obligatoires |
| 5 | Recherche & consultation | F-40 M, F-41 M, F-42 C | Plein texte, filtres, favoris, recommandations | Index OpenSearch, Favori, Consultation | M4, OpenSearch | Ne jamais révéler un document non autorisé |
| 6 | Versions & validation | F-50 M, F-51 M, F-52 S | Historique, comparaison, restauration, workflow paramétrable | VersionDocument, Workflow, EtapeWorkflow, Validation, HistoriqueStatut | M2, M4 | Version soumise figée ; signature du valideur |
| 7 | Partage & diffusion | F-60 M, F-61 M, F-62 S, F-63 C | Publication ciblée et programmée, partage, bibliothèque ouverte, LMS | Partage, Publication, Licence | M6 | Publication interdite sans validation |
| 8 | Sécurisation des évaluations | F-70 M, F-71 S, F-72 S | Espace confidentiel, filigrane, publication auto du corrigé | PolitiqueConfidentialite, AccesNominatif, JournalAudit | M6, M7 | Chiffrement, absence de fuite par recherche, cache, mobile |
| 9 | Archivage & statistiques | F-80 M, F-81 S, F-82 S | Archivage annuel, reconduction, tableaux de bord, rapports | Archive, AnneeAcademique, vues statistiques | M6, M7 | Définition du « taux de couverture » (AMB-06) |
| 10 | Paiement & téléchargement payant | F-90 S, F-91 S, F-92 S, F-93 C, F-94 C, F-95 S, F-96 S, F-97 S, F-98 C, F-99 S | Catalogue, prix, commandes, paiement mobile money, droits de téléchargement | Tarif, Pack, Commande, Transaction, DroitTelechargement, Remboursement | M7, M1 | Règles impératives (gratuité, consentement, idempotence) |
| 11 | Correction des copies | F-100 M, F-101 M, F-102 M, F-103 M, F-104 M, F-105 S, F-106 S, F-107 S, F-108 S, F-109 M, F-110 S, F-111 M, F-112 à F-116 S | Sessions, collecte, anonymat, annotation, notes, restitution, IA | SessionCorrection, Copie, Anonymat, Annotation, PointQuestion, Note, Arbitrage, DemandeRevision | M8, M1 | Anonymat, plafonds du barème, verrouillage après délibération |

### 2.3 Les neuf profils et leur module d'entrée

| Profil [CDC §2] | Modules principalement utilisés |
|---|---|
| Administrateur plateforme | M1 (établissements, référentiels communs), supervision, sauvegardes |
| Administrateur d'établissement | M1, M2 (modèles), M6 (circuits), M7 (politique de partage), M9, M10 (prix) |
| Valideur pédagogique | M6, M8 |
| Enseignant auteur | M2, M3, M4, M6, M7, M8, M11 |
| Co-auteur | M2, M6 (sur les documents partagés) |
| Apprenant | M5, M7 (consultation), M10 (achat), M11 (dépôt, restitution, révision) |
| Parent | M5, M7 (documents de l'enfant), M10 (achat), consentements |
| Documentaliste / archiviste | M4, M9 |
| Gestionnaire financier | M10 |

**Rôles contextuels proposés [PROP]** (ce ne sont pas des profils supplémentaires mais des droits attribués sur un objet) : *co-auteur* d'un document, *valideur désigné* d'une étape, *correcteur* d'une session, *arbitre* et *président de jury* d'une session. Voir la matrice des rôles (`documentation/security/06-matrice-roles-permissions.md`) et l'ambiguïté AMB-02.

### 2.4 Cartographie des processus métier

```mermaid
flowchart LR
    subgraph P1["P1 — Administrer"]
        P1a[Paramétrer un établissement] --> P1b[Importer structures et comptes] --> P1c[Affecter enseignants et rattacher apprenants]
    end
    subgraph P2["P2 — Produire"]
        P2a[Créer depuis un modèle / importer] --> P2b[Renseigner les métadonnées] --> P2c[Co-éditer et versionner]
    end
    subgraph P3["P3 — Valider"]
        P3a[Soumettre] --> P3b{Conforme ?}
        P3b -- non --> P3c[À réviser] --> P2c
        P3b -- oui --> P3d[Valider et signer]
    end
    subgraph P4["P4 — Diffuser"]
        P4a[Publier pour une cible / programmer] --> P4b[Partager / bibliothèque ouverte] --> P4c[Mettre en vente]
    end
    subgraph P5["P5 — Évaluer"]
        P5a[Verrouiller le sujet] --> P5b[Épreuve] --> P5c[Collecter et anonymiser les copies] --> P5d[Corriger / double correction] --> P5e[Arbitrer] --> P5f[Délibération externe] --> P5g[Restituer et exporter les notes]
    end
    subgraph P6["P6 — Conserver"]
        P6a[Archiver en fin d'année] --> P6b[Reconduire l'année suivante]
    end
    P1 --> P2 --> P3 --> P4 --> P6
    P3d -->|sujet d'examen| P5a
    P5g --> P6
```
