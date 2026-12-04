# 08 — Dictionnaire des données

> Généré automatiquement à partir du modèle physique (`documentation/database/mpd/*.sql`) par `scripts/gen_dictionnaire.py` : il ne peut pas diverger du script SQL. Les contraintes CHECK, clés étrangères et index figurent dans le SQL.
> Colonnes communes non répétées : `id` (BIGINT UNSIGNED, clé primaire technique), `cree_le` / `modifie_le` (DATETIME(6), UTC).
> **103 tables, 640 colonnes décrites.**


## 01 — Structures institutionnelles, référentiels, utilisateurs

### `pays`

Pays (systèmes éducatifs paramétrables)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `code_iso` | CHAR(2) | Non |  | Code ISO 3166-1 alpha-2 |
| `nom` | VARCHAR(100) | Non |  | Nom du pays |
| `devise` | CHAR(3) | Non | 'XOF' | Devise ISO 4217 par défaut |
| `langue_defaut` | VARCHAR(10) | Non | 'fr' | Langue par défaut (BCP 47) |

### `region`

Régions administratives

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `pays_id` | BIGINT UNSIGNED | Non |  | Pays |
| `code` | VARCHAR(20) | Non |  | Code administratif |
| `nom` | VARCHAR(100) | Non |  | Nom de la région |

### `type_etablissement`

Types d'établissements

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `code` | VARCHAR(30) | Non |  | Code (ECOLE, COLLEGE, LYCEE, UNIVERSITE, CENTRE_FP...) |
| `libelle` | VARCHAR(100) | Non |  | Libellé |
| `ordre_enseignement` | VARCHAR(20) | Non |  | PRIMAIRE, MOYEN, SECONDAIRE, SUPERIEUR, PRO, MIXTE |

### `etablissement`

Établissements (tenants)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `uuid` | UUID | Non |  | Identifiant exposé (en-tête X-Etablissement) |
| `type_etablissement_id` | BIGINT UNSIGNED | Non |  | Type |
| `region_id` | BIGINT UNSIGNED | Non |  | Région |
| `nom` | VARCHAR(255) | Non |  | Nom officiel |
| `sigle` | VARCHAR(30) | Oui |  | Sigle (UASZ, UADB...) |
| `code_officiel` | VARCHAR(50) | Oui |  | Code ministériel |
| `logo_objet` | VARCHAR(255) | Oui |  | Clé de l'objet logo dans le stockage |
| `langue_defaut` | VARCHAR(10) | Non | 'fr' | Langue par défaut de l'interface |
| `fuseau_horaire` | VARCHAR(50) | Non | 'Africa/Dakar' | Fuseau horaire |
| `devise` | CHAR(3) | Non | 'XOF' | Devise de tarification |
| `theme` | JSON | Oui |  | Couleurs et identité visuelle |
| `actif` | TINYINT(1) | Non | 1 | Établissement actif |

### `parametre_institutionnel`

Paramètres institutionnels (clé/valeur)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Oui |  | NULL = valeur par défaut de la plateforme |
| `cle` | VARCHAR(100) | Non |  | Ex. fichier.taille_max_mo, validation.delai_jours |
| `valeur` | JSON | Non |  | Valeur typée |
| `modifie_par_id` | BIGINT UNSIGNED | Oui |  | Dernier auteur de la modification |

### `referentiel_pedagogique`

Programmes officiels, maquettes, référentiels de compétences

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `pays_id` | BIGINT UNSIGNED | Non |  | Pays du référentiel |
| `etablissement_id` | BIGINT UNSIGNED | Oui |  | NULL = national ; sinon extension locale |
| `nom` | VARCHAR(255) | Non |  | Ex. Curriculum de l'éducation de base |
| `ordre_enseignement` | VARCHAR(20) | Non |  | PRIMAIRE, MOYEN, SECONDAIRE, SUPERIEUR, PRO |
| `version` | VARCHAR(30) | Non |  | Version officielle |
| `actif` | TINYINT(1) | Non | 1 |  |

### `discipline`

Disciplines

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `referentiel_id` | BIGINT UNSIGNED | Non |  | Référentiel d'appartenance |
| `code` | VARCHAR(30) | Non |  |  |
| `nom` | VARCHAR(150) | Non |  | Ex. Mathématiques, Informatique |

### `competence`

Compétences (curriculum par compétences, acquis d'apprentissage)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `referentiel_id` | BIGINT UNSIGNED | Non |  |  |
| `parent_id` | BIGINT UNSIGNED | Oui |  | Compétence parente (arborescence) |
| `code` | VARCHAR(50) | Non |  |  |
| `libelle` | VARCHAR(500) | Non |  |  |

### `licence`

Licences

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `code` | VARCHAR(50) | Non |  | CC-BY-4.0, CC-BY-NC-SA-4.0, INTERNE... |
| `libelle` | VARCHAR(255) | Non |  |  |
| `url` | VARCHAR(500) | Oui |  |  |
| `autorise_commerce` | TINYINT(1) | Non | 0 | Compatible avec une vente |

### `utilisateur`

Comptes (un compte unique, plusieurs établissements)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `uuid` | UUID | Non |  |  |
| `email` | VARCHAR(254) | Oui |  | Identifiant de connexion (unique) |
| `telephone` | VARCHAR(20) | Oui |  | Format E.164 |
| `nom` | VARCHAR(150) | Non |  |  |
| `prenoms` | VARCHAR(150) | Non |  |  |
| `date_naissance` | DATE | Oui |  | Nécessaire pour la règle des mineurs |
| `langue` | VARCHAR(10) | Non | 'fr' |  |
| `password` | VARCHAR(255) | Non |  | Hachage Argon2id (format Django) |
| `totp_secret_chiffre` | VARBINARY(255) | Oui |  | Secret TOTP chiffré |
| `totp_actif` | TINYINT(1) | Non | 0 |  |
| `is_active` | TINYINT(1) | Non | 1 |  |
| `is_platform_admin` | TINYINT(1) | Non | 0 | Administrateur plateforme (aucun accès au contenu confidentiel) |
| `derniere_connexion` | DATETIME(6) | Oui |  |  |

### `role`

Rôles (9 profils du CDC)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `code` | VARCHAR(40) | Non |  | ADMIN_PLATEFORME, ADMIN_ETAB, VALIDEUR, ENSEIGNANT, CO_AUTEUR, APPRENANT, PARENT, DOCUMENTALISTE, GESTIONNAIRE_FINANCIER |
| `libelle` | VARCHAR(100) | Non |  |  |
| `exige_2fa` | TINYINT(1) | Non | 0 | RG-40 |
| `systeme` | TINYINT(1) | Non | 1 | Rôle livré (non supprimable) |

### `permission`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `code` | VARCHAR(100) | Non |  | Ex. document.publier |
| `description` | VARCHAR(255) | Non |  |  |

### `role_permission`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `role_id` | BIGINT UNSIGNED | Non |  |  |
| `permission_id` | BIGINT UNSIGNED | Non |  |  |

### `appartenance_etablissement`

Rattachement d'un compte à un établissement (RG-04)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `utilisateur_id` | BIGINT UNSIGNED | Non |  |  |
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `statut` | VARCHAR(15) | Non | 'ACTIVE' |  |
| `date_debut` | DATE | Non |  |  |
| `date_fin` | DATE | Oui |  |  |
| `matricule` | VARCHAR(50) | Oui |  | Matricule local (élève, étudiant, agent) |

### `affectation_role`

RBAC : rôle d'un utilisateur dans un périmètre (RG-01, RG-02)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Oui |  | NULL pour un rôle de plateforme |
| `utilisateur_id` | BIGINT UNSIGNED | Non |  |  |
| `role_id` | BIGINT UNSIGNED | Non |  |  |
| `type_perimetre` | VARCHAR(15) | Non | 'ETABLISSEMENT' |  |
| `perimetre_id` | BIGINT UNSIGNED | Oui |  | Identifiant de la structure (cible_pedagogique, departement, discipline) |
| `date_debut` | DATE | Non |  |  |
| `date_fin` | DATE | Oui |  |  |
| `attribue_par_id` | BIGINT UNSIGNED | Oui |  |  |

### `consentement`

Consentements horodatés (loi 2008-12, mineurs) ; historisés, jamais modifiés

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `concerne_id` | BIGINT UNSIGNED | Non |  | Personne concernée (souvent un mineur) |
| `donne_par_id` | BIGINT UNSIGNED | Oui |  | Parent ou tuteur, ou la personne elle-même |
| `finalite` | VARCHAR(60) | Non |  | Ex. TRAITEMENT_DONNEES, IA_CORRECTION, ACHAT |
| `version_texte` | VARCHAR(20) | Non |  | Version du texte d'information présenté |
| `accorde` | TINYINT(1) | Non |  |  |
| `date_decision` | DATETIME(6) | Non |  |  |
| `preuve_objet` | VARCHAR(255) | Oui |  | Pièce justificative (consentement papier) |

### `annee_academique`

Années scolaires ou universitaires

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `libelle` | VARCHAR(20) | Non |  | Ex. 2025-2026 |
| `date_debut` | DATE | Non |  |  |
| `date_fin` | DATE | Non |  |  |
| `statut` | VARCHAR(10) | Non | 'OUVERTE' |  |

### `cycle`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `code` | VARCHAR(30) | Non |  | Ex. ELEMENTAIRE, MOYEN, LICENCE, MASTER |
| `libelle` | VARCHAR(100) | Non |  |  |

### `niveau`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `cycle_id` | BIGINT UNSIGNED | Non |  |  |
| `code` | VARCHAR(20) | Non |  | CI, CP, ..., 6E, ..., TLE, L1, M1... |
| `libelle` | VARCHAR(100) | Non |  |  |
| `rang` | SMALLINT | Non |  |  |

### `chapitre`

Chapitres du programme

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `discipline_id` | BIGINT UNSIGNED | Non |  |  |
| `niveau_code` | VARCHAR(20) | Oui |  | Niveau du programme officiel (code commun) |
| `etablissement_id` | BIGINT UNSIGNED | Oui |  | NULL = programme officiel ; sinon chapitre local |
| `titre` | VARCHAR(255) | Non |  |  |
| `rang` | SMALLINT | Non | 0 |  |

### `chapitre_competence`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `chapitre_id` | BIGINT UNSIGNED | Non |  |  |
| `competence_id` | BIGINT UNSIGNED | Non |  |  |

### `cible_pedagogique`

Cible pédagogique (supertype : classe, groupe, filière, formation, UE, EC)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `type_cible` | VARCHAR(15) | Non |  |  |
| `libelle` | VARCHAR(255) | Non |  | Libellé dénormalisé pour l'affichage |
| `annee_id` | BIGINT UNSIGNED | Oui |  | Année (classes, groupes) ; NULL pour UE/EC pérennes |

### `serie`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `code` | VARCHAR(10) | Non |  | L1, L2, S1, S2, T1... (secondaire) |
| `libelle` | VARCHAR(100) | Non |  |  |

### `classe`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `cible_id` | BIGINT UNSIGNED | Non |  |  |
| `annee_id` | BIGINT UNSIGNED | Non |  |  |
| `niveau_id` | BIGINT UNSIGNED | Non |  |  |
| `serie_id` | BIGINT UNSIGNED | Oui |  |  |
| `libelle` | VARCHAR(50) | Non |  | Ex. CM2 A, 2nde S2 |

### `departement`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `nom` | VARCHAR(150) | Non |  |  |
| `responsable_id` | BIGINT UNSIGNED | Oui |  | Chef de département |

### `filiere`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `cible_id` | BIGINT UNSIGNED | Non |  |  |
| `departement_id` | BIGINT UNSIGNED | Non |  |  |
| `nom` | VARCHAR(150) | Non |  |  |

### `formation`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `cible_id` | BIGINT UNSIGNED | Non |  |  |
| `filiere_id` | BIGINT UNSIGNED | Non |  |  |
| `intitule` | VARCHAR(255) | Non |  | Ex. Master MIO |
| `grade` | VARCHAR(10) | Non |  |  |

### `semestre`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `formation_id` | BIGINT UNSIGNED | Non |  |  |
| `numero` | TINYINT UNSIGNED | Non |  |  |

### `unite_enseignement`

Unités d'enseignement (LMD)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `cible_id` | BIGINT UNSIGNED | Non |  |  |
| `semestre_id` | BIGINT UNSIGNED | Non |  |  |
| `code` | VARCHAR(30) | Non |  |  |
| `intitule` | VARCHAR(255) | Non |  |  |
| `credits_ects` | DECIMAL(4,1) | Non |  |  |
| `responsable_id` | BIGINT UNSIGNED | Oui |  | Responsable d'UE (valideur potentiel) |

### `element_constitutif`

Éléments constitutifs (LMD)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `cible_id` | BIGINT UNSIGNED | Non |  |  |
| `ue_id` | BIGINT UNSIGNED | Non |  |  |
| `discipline_id` | BIGINT UNSIGNED | Oui |  |  |
| `code` | VARCHAR(30) | Non |  |  |
| `intitule` | VARCHAR(255) | Non |  |  |
| `credits_ects` | DECIMAL(4,1) | Oui |  |  |
| `volume_horaire` | SMALLINT UNSIGNED | Oui |  | Heures (CM+TD+TP) |

### `groupe_apprenants`

Groupes (CDC F-60 : « publier pour un groupe »)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `cible_id` | BIGINT UNSIGNED | Non |  |  |
| `parent_cible_id` | BIGINT UNSIGNED | Oui |  | Classe ou EC de rattachement |
| `nom` | VARCHAR(100) | Non |  |  |
| `type_groupe` | VARCHAR(10) | Non | 'LIBRE' |  |

### `affectation_enseignant`

F-05 : affectation d'un enseignant à une classe, une UE/EC, une discipline

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `enseignant_id` | BIGINT UNSIGNED | Non |  |  |
| `annee_id` | BIGINT UNSIGNED | Non |  |  |
| `cible_id` | BIGINT UNSIGNED | Non |  |  |
| `discipline_id` | BIGINT UNSIGNED | Oui |  |  |

### `rattachement_apprenant`

Inscription pédagogique (importée ou synchronisée, pas une scolarité)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `apprenant_id` | BIGINT UNSIGNED | Non |  |  |
| `annee_id` | BIGINT UNSIGNED | Non |  |  |
| `cible_id` | BIGINT UNSIGNED | Non |  |  |
| `source` | VARCHAR(10) | Non | 'SAISIE' |  |

### `rattachement_parent`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `parent_id` | BIGINT UNSIGNED | Non |  |  |
| `apprenant_id` | BIGINT UNSIGNED | Non |  |  |
| `lien` | VARCHAR(10) | Non |  |  |
| `verifie` | TINYINT(1) | Non | 0 | Lien vérifié par l'établissement |

## 02 — Gestion documentaire et workflow

### `type_document`

Typologie du CDC §3

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `code` | VARCHAR(50) | Non |  | Ex. FICHE_PREPARATION, SYLLABUS_UE, SUJET_EXAMEN_S1 |
| `libelle` | VARCHAR(150) | Non |  |  |
| `ordre_enseignement` | VARCHAR(20) | Non |  | TOUS, PRIMAIRE, MOYEN_SECONDAIRE, SUPERIEUR |
| `sensible` | TINYINT(1) | Non | 0 | 1 = sujet ou corrigé : branche Verrouillé, invendable avant l'épreuve |

### `modele_document`

Modèles administrables sans code (F-11)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Oui |  | NULL = modèle national |
| `type_document_id` | BIGINT UNSIGNED | Non |  |  |
| `nom` | VARCHAR(255) | Non |  |  |
| `structure` | JSON | Non |  | Squelette Tiptap (sections pré-remplies) |
| `entete` | JSON | Non |  | Gabarit de l'entête institutionnel (F-12) |
| `champs_imposes` | JSON | Oui |  | Métadonnées imposées ou pré-remplies |
| `actif` | TINYINT(1) | Non | 1 |  |

### `document`

Documents pédagogiques ; métadonnées de l'annexe 9.1 portées en colonnes

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `uuid` | UUID | Non |  |  |
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `type_document_id` | BIGINT UNSIGNED | Non |  |  |
| `modele_id` | BIGINT UNSIGNED | Oui |  |  |
| `annee_id` | BIGINT UNSIGNED | Non |  | Année scolaire ou universitaire (annexe 9.1) |
| `niveau_id` | BIGINT UNSIGNED | Oui |  | Niveau / cycle |
| `cible_id` | BIGINT UNSIGNED | Oui |  | Classe, filière ou UE/EC de rattachement |
| `discipline_id` | BIGINT UNSIGNED | Non |  |  |
| `licence_id` | BIGINT UNSIGNED | Non |  |  |
| `origine_id` | BIGINT UNSIGNED | Oui |  | Document d'origine (reconduction ou réutilisation) |
| `titre` | VARCHAR(500) | Non |  |  |
| `statut` | VARCHAR(12) | Non | 'BROUILLON' |  |
| `confidentialite` | VARCHAR(12) | Non | 'INTERNE' |  |
| `personnel` | TINYINT(1) | Non | 0 | Document personnel non diffusé : circuit désactivé |
| `langue` | VARCHAR(10) | Non | 'fr' | BCP 47 : fr, en, wo, ff, srr, dyo, ar... |
| `duree_minutes` | INT UNSIGNED | Oui |  | Durée / volume horaire (facultatif) |
| `prerequis` | TEXT | Oui |  |  |
| `metadonnees_ext` | JSON | Oui |  | Métadonnées complémentaires LOM / Dublin Core |
| `version_courante_id` | BIGINT UNSIGNED | Oui |  | Version de travail |
| `version_publiee_id` | BIGINT UNSIGNED | Oui |  | Version visible des destinataires |
| `date_epreuve` | DATETIME(6) | Oui |  | Sujets d'examen : fin du verrouillage |
| `cree_par_id` | BIGINT UNSIGNED | Non |  |  |

### `document_chapitre`

F-30 : un document couvre un ou plusieurs chapitres

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `document_id` | BIGINT UNSIGNED | Non |  |  |
| `chapitre_id` | BIGINT UNSIGNED | Non |  |  |

### `document_competence`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `document_id` | BIGINT UNSIGNED | Non |  |  |
| `competence_id` | BIGINT UNSIGNED | Non |  |  |

### `auteur_document`

Auteurs et co-auteurs (annexe 9.1 : auteur(s) obligatoire)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `document_id` | BIGINT UNSIGNED | Non |  |  |
| `utilisateur_id` | BIGINT UNSIGNED | Non |  |  |
| `role_auteur` | VARCHAR(10) | Non | 'AUTEUR' |  |
| `droit` | VARCHAR(12) | Non | 'MODIFICATION' |  |
| `consent_vente_le` | DATETIME(6) | Oui |  | Consentement de l'auteur à la vente (RG-21) |

### `version_document`

Versions immuables une fois figées (F-50)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `document_id` | BIGINT UNSIGNED | Non |  |  |
| `numero_majeur` | SMALLINT UNSIGNED | Non |  |  |
| `numero_mineur` | SMALLINT UNSIGNED | Non |  |  |
| `contenu` | JSON | Oui |  | Contenu Tiptap (NULL si document purement importé) |
| `empreinte_sha256` | CHAR(64) | Oui |  | Calculée au gel |
| `figee` | TINYINT(1) | Non | 0 | 1 dès la soumission : contenu immuable (RG-08) |
| `origine_version_id` | BIGINT UNSIGNED | Oui |  | Version restaurée (F-50) |
| `revision` | INT UNSIGNED | Non | 0 | Compteur de verrou optimiste |
| `commentaire` | VARCHAR(500) | Oui |  |  |
| `auteur_id` | BIGINT UNSIGNED | Non |  |  |

### `fichier`

Références des objets stockés (le contenu est dans le stockage objet)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `uuid` | UUID | Non |  |  |
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `cle_objet` | VARCHAR(500) | Non |  | t/{etab}/{domaine}/{uuid} — jamais le nom d'origine |
| `nom_origine` | VARCHAR(255) | Non |  |  |
| `type_mime` | VARCHAR(150) | Non |  | Type détecté sur le contenu, pas sur l'extension |
| `taille_octets` | BIGINT UNSIGNED | Non |  |  |
| `sha256` | CHAR(64) | Oui |  |  |
| `chiffre` | TINYINT(1) | Non | 0 |  |
| `cle_donnees_chiffree` | VARBINARY(512) | Oui |  | DEK chiffrée par la clé maîtresse (fichiers confidentiels) |
| `statut_analyse` | VARCHAR(10) | Non | 'EN_ATTENTE' |  |
| `apercu_objet` | VARCHAR(500) | Oui |  | PDF d'aperçu généré (F-21) |
| `texte_extrait` | LONGTEXT | Oui |  | Texte extrait / OCR (F-22) pour l'index |
| `url_externe` | VARCHAR(2000) | Oui |  | Ressource externe (lien) |
| `televerse_par_id` | BIGINT UNSIGNED | Non |  |  |

### `version_fichier`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `version_id` | BIGINT UNSIGNED | Non |  |  |
| `fichier_id` | BIGINT UNSIGNED | Non |  |  |
| `rang` | SMALLINT UNSIGNED | Non | 0 |  |

### `mot_cle`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Oui |  | NULL = vocabulaire contrôlé national |
| `libelle` | VARCHAR(100) | Non |  |  |
| `controle` | TINYINT(1) | Non | 0 | 1 = taxonomie contrôlée (F-32) |

### `document_mot_cle`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `document_id` | BIGINT UNSIGNED | Non |  |  |
| `mot_cle_id` | BIGINT UNSIGNED | Non |  |  |

### `workflow`

Circuit paramétrable par établissement et type (F-51)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `type_document_id` | BIGINT UNSIGNED | Non |  |  |
| `nom` | VARCHAR(150) | Non |  |  |
| `actif` | TINYINT(1) | Non | 1 |  |

### `etape_workflow`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `workflow_id` | BIGINT UNSIGNED | Non |  |  |
| `rang` | TINYINT UNSIGNED | Non |  |  |
| `nom` | VARCHAR(150) | Non |  | Ex. Chef de département, Comité pédagogique |
| `delai_jours` | SMALLINT UNSIGNED | Non | 7 |  |
| `regle_designation` | VARCHAR(12) | Non | 'ROLE' |  |
| `role_id` | BIGINT UNSIGNED | Oui |  | Rôle valideur si désignation par rôle et périmètre |
| `decision_requise` | VARCHAR(8) | Non | 'UN' | UN valideur suffit ou TOUS |

### `designation_valideur`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etape_id` | BIGINT UNSIGNED | Non |  |  |
| `utilisateur_id` | BIGINT UNSIGNED | Non |  |  |
| `cible_id` | BIGINT UNSIGNED | Oui |  | Restreint la désignation à une cible |

### `validation`

Une ligne par passage dans une étape (RG-09, RG-10)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `version_id` | BIGINT UNSIGNED | Non |  | Version figée examinée |
| `etape_id` | BIGINT UNSIGNED | Non |  |  |
| `valideur_id` | BIGINT UNSIGNED | Oui |  | Renseigné à la décision |
| `decision` | VARCHAR(10) | Non | 'EN_ATTENTE' |  |
| `commentaire` | TEXT | Oui |  |  |
| `echeance` | DATETIME(6) | Non |  |  |
| `decide_le` | DATETIME(6) | Oui |  |  |
| `signature` | CHAR(64) | Oui |  | SHA-256(empreinte version ∥ valideur ∥ horodatage) |

### `commentaire_validation`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `validation_id` | BIGINT UNSIGNED | Non |  |  |
| `auteur_id` | BIGINT UNSIGNED | Non |  |  |
| `texte` | TEXT | Non |  |  |
| `ancrage` | JSON | Oui |  | Position dans le document |

### `historique_statut`

Traçabilité des transitions (ajout seul)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `document_id` | BIGINT UNSIGNED | Non |  |  |
| `version_id` | BIGINT UNSIGNED | Oui |  |  |
| `de_statut` | VARCHAR(12) | Oui |  |  |
| `vers_statut` | VARCHAR(12) | Non |  |  |
| `acteur_id` | BIGINT UNSIGNED | Oui |  | NULL = système (planificateur) |
| `motif` | VARCHAR(500) | Oui |  |  |

### `notification`

F-52 ; le contenu des notifications ne révèle jamais un sujet confidentiel

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Oui |  |  |
| `destinataire_id` | BIGINT UNSIGNED | Non |  |  |
| `canal` | VARCHAR(10) | Non |  |  |
| `type_evenement` | VARCHAR(60) | Non |  |  |
| `titre` | VARCHAR(255) | Non |  |  |
| `corps` | TEXT | Oui |  |  |
| `lien` | VARCHAR(500) | Oui |  |  |
| `statut` | VARCHAR(10) | Non | 'A_ENVOYER' |  |
| `lu_le` | DATETIME(6) | Oui |  |  |

### `partage`

F-61

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `document_id` | BIGINT UNSIGNED | Non |  |  |
| `destinataire_id` | BIGINT UNSIGNED | Non |  | Collègue |
| `droit` | VARCHAR(12) | Non |  |  |
| `expire_le` | DATETIME(6) | Oui |  |  |
| `partage_par_id` | BIGINT UNSIGNED | Non |  |  |

### `publication`

F-60, F-62

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `document_id` | BIGINT UNSIGNED | Non |  |  |
| `version_id` | BIGINT UNSIGNED | Non |  | Version validée publiée |
| `portee` | VARCHAR(12) | Non | 'CIBLE' |  |
| `cible_id` | BIGINT UNSIGNED | Oui |  |  |
| `obligatoire` | TINYINT(1) | Non | 0 | Ressource obligatoire pour la cible : gratuite (RG-19) |
| `date_publication` | DATETIME(6) | Non |  |  |
| `statut` | VARCHAR(10) | Non | 'PROGRAMMEE' |  |
| `publie_par_id` | BIGINT UNSIGNED | Non |  |  |

### `favori`

F-42 (C)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `utilisateur_id` | BIGINT UNSIGNED | Non |  |  |
| `document_id` | BIGINT UNSIGNED | Non |  |  |

### `consultation`

Statistiques et historique de consultation

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `document_id` | BIGINT UNSIGNED | Non |  |  |
| `utilisateur_id` | BIGINT UNSIGNED | Non |  |  |
| `type_acces` | VARCHAR(15) | Non |  |  |

### `signalement`

Signalement de contenus non conformes (CDC §8.5)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `document_id` | BIGINT UNSIGNED | Non |  |  |
| `auteur_id` | BIGINT UNSIGNED | Non |  |  |
| `motif` | VARCHAR(30) | Non |  |  |
| `description` | TEXT | Oui |  |  |
| `statut` | VARCHAR(10) | Non | 'OUVERT' |  |
| `traite_par_id` | BIGINT UNSIGNED | Oui |  |  |

### `acces_nominatif`

Espace confidentiel : seules ces personnes accèdent au contenu (F-70, RG-03)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `document_id` | BIGINT UNSIGNED | Non |  |  |
| `utilisateur_id` | BIGINT UNSIGNED | Non |  |  |
| `motif` | VARCHAR(12) | Non |  | AUTEUR, CO_AUTEUR, VALIDEUR |
| `telechargement` | TINYINT(1) | Non | 0 | Téléchargement autorisé avant l'épreuve (F-71) |
| `designe_par_id` | BIGINT UNSIGNED | Non |  |  |
| `revoque_le` | DATETIME(6) | Oui |  |  |

### `cloture_annee`

F-80 : remplace l'entité « Archive » (l'archivage est un statut, pas une copie)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `annee_id` | BIGINT UNSIGNED | Non |  |  |
| `lancee_par_id` | BIGINT UNSIGNED | Non |  |  |
| `statut` | VARCHAR(10) | Non | 'EN_COURS' |  |
| `nb_archives` | INT UNSIGNED | Non | 0 |  |
| `debut_le` | DATETIME(6) | Non | CURRENT_TIMESTAMP(6) |  |
| `fin_le` | DATETIME(6) | Oui |  |  |

## 03 — Évaluations et correction

### `banque_question`

F-13

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `proprietaire_id` | BIGINT UNSIGNED | Non |  |  |
| `discipline_id` | BIGINT UNSIGNED | Non |  |  |
| `nom` | VARCHAR(255) | Non |  |  |
| `partagee` | TINYINT(1) | Non | 0 |  |

### `question`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `banque_id` | BIGINT UNSIGNED | Non |  |  |
| `chapitre_id` | BIGINT UNSIGNED | Oui |  |  |
| `competence_id` | BIGINT UNSIGNED | Oui |  |  |
| `type_question` | VARCHAR(10) | Non |  |  |
| `enonce` | JSON | Non |  | Contenu riche (LaTeX, images) |
| `reponses` | JSON | Oui |  | Propositions et réponse(s) correcte(s) |
| `difficulte` | TINYINT UNSIGNED | Non | 2 |  |
| `points_defaut` | DECIMAL(6,2) | Non | 1.00 |  |

### `evaluation`

Remplace « SujetEvaluation » : le sujet est un document de type sensible

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `uuid` | UUID | Non |  |  |
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `cible_id` | BIGINT UNSIGNED | Non |  | Classe, groupe, UE ou EC évalués |
| `annee_id` | BIGINT UNSIGNED | Non |  |  |
| `intitule` | VARCHAR(255) | Non |  |  |
| `type_evaluation` | VARCHAR(12) | Non |  |  |
| `mode_notation` | VARCHAR(12) | Non | 'POINTS' | COMPETENCES au primaire (RG-31) |
| `document_sujet_id` | BIGINT UNSIGNED | Oui |  |  |
| `document_corrige_id` | BIGINT UNSIGNED | Oui |  |  |
| `date_epreuve` | DATETIME(6) | Oui |  |  |
| `duree_minutes` | SMALLINT UNSIGNED | Oui |  |  |
| `graine_tirage` | VARCHAR(64) | Oui |  | Sujet généré par tirage (reproductible) |
| `responsable_id` | BIGINT UNSIGNED | Non |  |  |

### `evaluation_question`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `evaluation_id` | BIGINT UNSIGNED | Non |  |  |
| `question_id` | BIGINT UNSIGNED | Non |  |  |
| `rang` | SMALLINT UNSIGNED | Non |  |  |

### `bareme`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `evaluation_id` | BIGINT UNSIGNED | Non |  |  |
| `total` | DECIMAL(6,2) | Non |  | Ex. 20.00 |
| `fige` | TINYINT(1) | Non | 0 | Figé à l'ouverture de la correction |

### `critere_evaluation`

Questions et sous-questions du barème (F-100)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `bareme_id` | BIGINT UNSIGNED | Non |  |  |
| `parent_id` | BIGINT UNSIGNED | Oui |  | Question parente (sous-question) |
| `code` | VARCHAR(20) | Non |  | Ex. Q1, Q1.a |
| `libelle` | VARCHAR(500) | Non |  |  |
| `points_max` | DECIMAL(6,2) | Oui |  | NULL en notation par compétences |
| `competence_id` | BIGINT UNSIGNED | Oui |  |  |
| `rang` | SMALLINT UNSIGNED | Non |  |  |

### `session_correction`

F-100 ; « Restitution » portée par les colonnes date_restitution / restituee_le

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `uuid` | UUID | Non |  |  |
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `evaluation_id` | BIGINT UNSIGNED | Non |  |  |
| `statut` | VARCHAR(12) | Non | 'PREPARATION' |  |
| `anonyme` | TINYINT(1) | Non | 1 |  |
| `double_correction` | TINYINT(1) | Non | 0 |  |
| `seuil_arbitrage` | DECIMAL(6,2) | Oui |  | Écart déclenchant l'arbitrage (F-106) |
| `date_limite_depot` | DATETIME(6) | Oui |  |  |
| `accepte_retard` | TINYINT(1) | Non | 0 |  |
| `date_restitution` | DATETIME(6) | Oui |  | F-109 |
| `restituee_le` | DATETIME(6) | Oui |  |  |
| `delai_revision_jours` | SMALLINT UNSIGNED | Oui |  | F-110 |
| `deliberation_le` | DATETIME(6) | Oui |  | Enregistrée manuellement ou reçue de la scolarité |
| `president_jury_id` | BIGINT UNSIGNED | Oui |  |  |
| `responsable_id` | BIGINT UNSIGNED | Non |  |  |

### `lot_numerisation`

Numérisation groupée et découpage (F-101)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `session_id` | BIGINT UNSIGNED | Non |  |  |
| `fichier_id` | BIGINT UNSIGNED | Non |  | PDF groupé numérisé |
| `statut` | VARCHAR(12) | Non | 'A_DECOUPER' |  |
| `decoupage` | JSON | Oui |  | Pages par copie détectées (codes QR) |
| `verifie_par_id` | BIGINT UNSIGNED | Oui |  |  |

### `copie`

F-101

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `uuid` | UUID | Non |  |  |
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `session_id` | BIGINT UNSIGNED | Non |  |  |
| `apprenant_id` | BIGINT UNSIGNED | Non |  | Jamais exposé au correcteur en session anonyme |
| `statut` | VARCHAR(14) | Non | 'ATTENDUE' |  |
| `fichier_original_id` | BIGINT UNSIGNED | Oui |  | Original immuable (RP-09) |
| `fichier_annote_id` | BIGINT UNSIGNED | Oui |  | Copie annotée générée à la restitution |
| `lot_id` | BIGINT UNSIGNED | Oui |  |  |
| `depose_le` | DATETIME(6) | Oui |  | Heure déclarée par le client (hors ligne) |
| `recu_le` | DATETIME(6) | Oui |  | Heure de réception serveur |
| `en_retard` | TINYINT(1) | Non | 0 |  |

### `anonymat`

F-102 ; lecture réservée au service d'anonymat

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `copie_id` | BIGINT UNSIGNED | Non |  |  |
| `session_id` | BIGINT UNSIGNED | Non |  |  |
| `numero` | VARCHAR(12) | Non |  | Aléatoire, non séquentiel |
| `identite_chiffree` | VARBINARY(512) | Non |  | Lien vers l'apprenant, chiffré |
| `leve_le` | DATETIME(6) | Oui |  |  |
| `leve_par_id` | BIGINT UNSIGNED | Oui |  |  |

### `correction`

Affectation et travail d'un correcteur (RG-29)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `copie_id` | BIGINT UNSIGNED | Non |  |  |
| `correcteur_id` | BIGINT UNSIGNED | Non |  |  |
| `rang` | TINYINT UNSIGNED | Non | 1 | 1 = première correction, 2 = double correction |
| `role_correction` | VARCHAR(10) | Non | 'CORRECTEUR' |  |
| `statut` | VARCHAR(10) | Non | 'AFFECTEE' |  |
| `total` | DECIMAL(6,2) | Oui |  |  |
| `commentaire_general` | TEXT | Oui |  |  |
| `affectee_le` | DATETIME(6) | Non | CURRENT_TIMESTAMP(6) |  |
| `terminee_le` | DATETIME(6) | Oui |  |  |

### `annotation`

Calque séparé de l'original (F-103, RP-09)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `correction_id` | BIGINT UNSIGNED | Non |  |  |
| `page` | SMALLINT UNSIGNED | Non |  |  |
| `type_annotation` | VARCHAR(12) | Non |  |  |
| `geometrie` | JSON | Non |  | Coordonnées normalisées, tracés du stylet |
| `texte` | TEXT | Oui |  |  |
| `symbole` | VARCHAR(20) | Oui |  |  |
| `critere_id` | BIGINT UNSIGNED | Oui |  | Question concernée |

### `commentaire_type`

Commentaires types réutilisables (F-103)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `proprietaire_id` | BIGINT UNSIGNED | Non |  |  |
| `session_id` | BIGINT UNSIGNED | Oui |  | NULL = bibliothèque personnelle |
| `texte` | VARCHAR(500) | Non |  |  |

### `point_question`

F-104 ; plafond du barème garanti par déclencheur (RP-08)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `correction_id` | BIGINT UNSIGNED | Non |  |  |
| `critere_id` | BIGINT UNSIGNED | Non |  |  |
| `points` | DECIMAL(6,2) | Oui |  |  |
| `maitrise` | VARCHAR(10) | Oui |  | Primaire : ACQUIS, EN_COURS, NON_ACQUIS |
| `origine` | VARCHAR(10) | Non | 'MANUELLE' |  |
| `validation_humaine_id` | BIGINT UNSIGNED | Oui |  | Obligatoire si origine = IA_VALIDEE (RG-33) |

### `note`

Note retenue d'une copie

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `copie_id` | BIGINT UNSIGNED | Non |  |  |
| `valeur` | DECIMAL(6,2) | Oui |  | NULL en notation par compétences |
| `source` | VARCHAR(12) | Non | 'CORRECTION_1' |  |
| `verrouillee` | TINYINT(1) | Non | 0 |  |
| `verrouillee_le` | DATETIME(6) | Oui |  |  |
| `autorisation_courante_id` | BIGINT UNSIGNED | Oui |  | Autorisation formelle en cours (RG-30) |

### `autorisation_modification_note`

Déverrouillage formel d'une note (RG-30)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `note_id` | BIGINT UNSIGNED | Non |  |  |
| `demandee_par_id` | BIGINT UNSIGNED | Non |  |  |
| `accordee_par_id` | BIGINT UNSIGNED | Oui |  | Président du jury ou chef d'établissement |
| `motif` | TEXT | Non |  |  |
| `statut` | VARCHAR(10) | Non | 'DEMANDEE' |  |
| `ancienne_valeur` | DECIMAL(6,2) | Oui |  |  |
| `nouvelle_valeur` | DECIMAL(6,2) | Oui |  |  |
| `decide_le` | DATETIME(6) | Oui |  |  |

### `arbitrage`

F-106

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `copie_id` | BIGINT UNSIGNED | Non |  |  |
| `ecart` | DECIMAL(6,2) | Non |  |  |
| `arbitre_id` | BIGINT UNSIGNED | Oui |  |  |
| `decision` | DECIMAL(6,2) | Oui |  |  |
| `motif` | TEXT | Oui |  |  |
| `decide_le` | DATETIME(6) | Oui |  |  |

### `demande_revision`

F-110

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `note_id` | BIGINT UNSIGNED | Non |  |  |
| `apprenant_id` | BIGINT UNSIGNED | Non |  |  |
| `motif` | TEXT | Non |  |  |
| `statut` | VARCHAR(10) | Non | 'OUVERTE' |  |
| `reponse` | TEXT | Oui |  |  |
| `traitee_par_id` | BIGINT UNSIGNED | Oui |  |  |
| `traitee_le` | DATETIME(6) | Oui |  |  |

## 04 — Gestion financière

### `entree_catalogue`

Remplace « Catalogue » : une entrée par document commercialisable

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `document_id` | BIGINT UNSIGNED | Non |  |  |
| `visible` | TINYINT(1) | Non | 0 |  |
| `pages_apercu` | TINYINT UNSIGNED | Non | 2 | Aperçu gratuit des premières pages (F-91) |
| `consentement_auteur_id` | BIGINT UNSIGNED | Oui |  | auteur_document ayant consenti (RG-21) |

### `tarif`

F-90, F-91 ; historisé (jamais modifié, on clôture et on recrée)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `entree_id` | BIGINT UNSIGNED | Non |  |  |
| `mode_acces` | VARCHAR(12) | Non |  |  |
| `montant` | DECIMAL(14,2) | Non | 0 |  |
| `devise` | CHAR(3) | Non | 'XOF' |  |
| `debut` | DATETIME(6) | Non |  |  |
| `fin` | DATETIME(6) | Oui |  |  |
| `fixe_par_id` | BIGINT UNSIGNED | Non |  | AE ou gestionnaire financier (RG-20) |

### `pack`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `nom` | VARCHAR(255) | Non |  |  |
| `montant` | DECIMAL(14,2) | Non |  |  |
| `devise` | CHAR(3) | Non | 'XOF' |  |
| `actif` | TINYINT(1) | Non | 1 |  |

### `pack_entree`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `pack_id` | BIGINT UNSIGNED | Non |  |  |
| `entree_id` | BIGINT UNSIGNED | Non |  |  |

### `fournisseur_paiement`

Les secrets ne sont PAS en base : gestionnaire de secrets

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `code` | VARCHAR(20) | Non |  | PAYDUNYA, PAYTECH, CINETPAY, SANDBOX |
| `environnement` | VARCHAR(12) | Non |  |  |
| `actif` | TINYINT(1) | Non | 0 |  |

### `moyen_paiement`

Moyens réellement offerts par chaque agrégateur (F-92)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `fournisseur_id` | BIGINT UNSIGNED | Non |  |  |
| `code` | VARCHAR(20) | Non |  |  |
| `actif` | TINYINT(1) | Non | 1 |  |

### `commande`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `uuid` | UUID | Non |  |  |
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `acheteur_id` | BIGINT UNSIGNED | Non |  |  |
| `beneficiaire_id` | BIGINT UNSIGNED | Oui |  | Enfant, si achat par un parent |
| `reference` | VARCHAR(30) | Non |  |  |
| `statut` | VARCHAR(20) | Non | 'PANIER' |  |
| `montant_total` | DECIMAL(14,2) | Non | 0 |  |
| `devise` | CHAR(3) | Non | 'XOF' |  |
| `cle_idempotence` | VARCHAR(64) | Non |  |  |

### `ligne_commande`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `commande_id` | BIGINT UNSIGNED | Non |  |  |
| `entree_id` | BIGINT UNSIGNED | Oui |  |  |
| `pack_id` | BIGINT UNSIGNED | Oui |  |  |
| `tarif_id` | BIGINT UNSIGNED | Oui |  | Tarif appliqué (traçabilité du prix) |
| `prix_unitaire` | DECIMAL(14,2) | Non |  | Prix figé à la validation |
| `quantite` | SMALLINT UNSIGNED | Non | 1 |  |

### `transaction_paiement`

Journal de toutes les transactions (RG-26) ; aucune donnée de carte (RG-25)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `uuid` | UUID | Non |  |  |
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `commande_id` | BIGINT UNSIGNED | Non |  |  |
| `fournisseur_id` | BIGINT UNSIGNED | Non |  |  |
| `moyen_id` | BIGINT UNSIGNED | Oui |  |  |
| `reference_externe` | VARCHAR(100) | Oui |  | Référence de l'agrégateur |
| `montant` | DECIMAL(14,2) | Non |  |  |
| `devise` | CHAR(3) | Non |  |  |
| `statut` | VARCHAR(25) | Non | 'INITIEE' |  |
| `cle_idempotence` | VARCHAR(64) | Non |  |  |
| `initiee_le` | DATETIME(6) | Non | CURRENT_TIMESTAMP(6) |  |
| `confirmee_le` | DATETIME(6) | Oui |  |  |

### `confirmation_paiement`

Notifications reçues : l'unicité garantit l'idempotence (RP-06)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `transaction_id` | BIGINT UNSIGNED | Oui |  | NULL si la référence est inconnue |
| `fournisseur_id` | BIGINT UNSIGNED | Non |  |  |
| `empreinte_charge` | CHAR(64) | Non |  | SHA-256 de la notification brute |
| `signature_valide` | TINYINT(1) | Non |  |  |
| `verifiee_serveur` | TINYINT(1) | Non | 0 | Statut revérifié par appel serveur à serveur |
| `statut_annonce` | VARCHAR(30) | Oui |  |  |
| `recue_le` | DATETIME(6) | Non | CURRENT_TIMESTAMP(6) |  |

### `recu`

F-96

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `commande_id` | BIGINT UNSIGNED | Non |  |  |
| `numero` | VARCHAR(30) | Non |  | Séquence sans trou par établissement et par année |
| `fichier_id` | BIGINT UNSIGNED | Oui |  |  |
| `emis_le` | DATETIME(6) | Non | CURRENT_TIMESTAMP(6) |  |

### `remboursement`

Procédure traçable (RG-24) ; montant cumulé ≤ montant payé vérifié par le service

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `transaction_id` | BIGINT UNSIGNED | Non |  |  |
| `motif` | VARCHAR(15) | Non |  |  |
| `description` | TEXT | Oui |  |  |
| `montant` | DECIMAL(14,2) | Non |  |  |
| `statut` | VARCHAR(10) | Non | 'DEMANDE' |  |
| `demande_par_id` | BIGINT UNSIGNED | Non |  |  |
| `valide_par_id` | BIGINT UNSIGNED | Oui |  |  |
| `reference_externe` | VARCHAR(100) | Oui |  |  |
| `execute_le` | DATETIME(6) | Oui |  |  |

### `droit_telechargement`

F-95 : créé uniquement après confirmation

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `ligne_commande_id` | BIGINT UNSIGNED | Non |  |  |
| `transaction_id` | BIGINT UNSIGNED | Non |  | Transaction CONFIRMEE (contrôlée par déclencheur) |
| `beneficiaire_id` | BIGINT UNSIGNED | Non |  |  |
| `document_id` | BIGINT UNSIGNED | Non |  |  |
| `jeton_hash` | CHAR(64) | Non |  | Seul le haché du jeton est stocké |
| `max_telechargements` | SMALLINT UNSIGNED | Non |  |  |
| `nb_telechargements` | SMALLINT UNSIGNED | Non | 0 |  |
| `expire_le` | DATETIME(6) | Non |  |  |
| `revoque` | TINYINT(1) | Non | 0 | Révoqué après remboursement |

### `historique_telechargement`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `droit_id` | BIGINT UNSIGNED | Non |  |  |
| `fichier_filigrane_sha256` | CHAR(64) | Oui |  | Empreinte du PDF filigrané remis (F-97) |
| `ip` | VARCHAR(45) | Oui |  |  |

## 05 — Intelligence artificielle, audit, outbox

### `fournisseur_ia`

Les clés API sont dans le gestionnaire de secrets, pas en base

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `nom` | VARCHAR(100) | Non |  |  |
| `type_service` | VARCHAR(12) | Non |  |  |
| `hebergement` | VARCHAR(10) | Non |  |  |
| `sans_entrainement_contractuel` | TINYINT(1) | Non | 0 | Engagement : pas d'entraînement sur nos données (RG-35) |
| `actif` | TINYINT(1) | Non | 0 |  |

### `modele_ia`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `fournisseur_id` | BIGINT UNSIGNED | Non |  |  |
| `nom` | VARCHAR(100) | Non |  |  |
| `version` | VARCHAR(50) | Non |  |  |
| `capacites` | JSON | Oui |  |  |

### `autorisation_fournisseur_ia`

Politique IA par établissement (PM §7.5)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `fournisseur_id` | BIGINT UNSIGNED | Non |  |  |
| `donnees_apprenants` | TINYINT(1) | Non | 0 | Copies anonymisées autorisées |
| `contenus_confidentiels` | TINYINT(1) | Non | 0 | Sujets non publiés : 0 par défaut |
| `autorise_par_id` | BIGINT UNSIGNED | Non |  |  |
| `autorise_le` | DATETIME(6) | Non | CURRENT_TIMESTAMP(6) |  |

### `traitement_ia`

Traçabilité de chaque appel (RP-11 : jamais de résultat fictif)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `uuid` | UUID | Non |  |  |
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `modele_id` | BIGINT UNSIGNED | Oui |  | NULL si aucun service configuré |
| `type_traitement` | VARCHAR(15) | Non |  |  |
| `statut` | VARCHAR(25) | Non | 'EN_FILE' |  |
| `objet_type` | VARCHAR(30) | Non |  | copie, document, session_correction... |
| `objet_id` | BIGINT UNSIGNED | Non |  |  |
| `entree_anonymisee` | TINYINT(1) | Non | 0 |  |
| `demande_par_id` | BIGINT UNSIGNED | Non |  |  |
| `erreur` | TEXT | Oui |  |  |
| `cout_estime` | DECIMAL(10,4) | Oui |  |  |
| `termine_le` | DATETIME(6) | Oui |  |  |

### `proposition_ia`

Inclut « RetourPedagogique » (nature = RETOUR)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `traitement_id` | BIGINT UNSIGNED | Non |  |  |
| `nature` | VARCHAR(15) | Non |  |  |
| `critere_id` | BIGINT UNSIGNED | Oui |  | Question concernée (correction) |
| `contenu` | JSON | Non |  |  |
| `limites` | TEXT | Non |  | Limites affichées avec la proposition |
| `statut` | VARCHAR(10) | Non | 'PROPOSEE' |  |

### `validation_humaine`

RG-33 : trace de la décision humaine

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `proposition_id` | BIGINT UNSIGNED | Non |  |  |
| `decideur_id` | BIGINT UNSIGNED | Non |  |  |
| `decision` | VARCHAR(10) | Non |  |  |
| `valeur_finale` | JSON | Oui |  |  |
| `decide_le` | DATETIME(6) | Non | CURRENT_TIMESTAMP(6) |  |

### `rapport_similitude`

F-108, F-113 ; aucune colonne de sanction : aucune décision automatique

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Non |  |  |
| `traitement_id` | BIGINT UNSIGNED | Non |  |  |
| `copie_id` | BIGINT UNSIGNED | Non |  |  |
| `taux` | DECIMAL(5,2) | Oui |  |  |
| `indice_generation_ia` | DECIMAL(5,2) | Oui |  | Indice, jamais une preuve (F-113) |
| `passages` | JSON | Oui |  |  |
| `sources` | JSON | Oui |  |  |
| `examine_par_id` | BIGINT UNSIGNED | Oui |  |  |
| `observation_enseignant` | TEXT | Oui |  |  |
| `explication_apprenant` | TEXT | Oui |  | RG-34 : l'apprenant peut s'expliquer |

### `journal_audit`

Ajout seul (déclencheurs) ; pas de FK pour ne jamais bloquer l'écriture d'un journal

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Oui |  |  |
| `acteur_id` | BIGINT UNSIGNED | Oui |  |  |
| `action` | VARCHAR(60) | Non |  | Ex. document.consulter, note.modifier, anonymat.lever |
| `objet_type` | VARCHAR(40) | Non |  |  |
| `objet_id` | BIGINT UNSIGNED | Oui |  |  |
| `resultat` | VARCHAR(8) | Non | 'SUCCES' |  |
| `ip` | VARCHAR(45) | Oui |  |  |
| `agent` | VARCHAR(255) | Oui |  |  |
| `details` | JSON | Oui |  |  |
| `empreinte_precedente` | CHAR(64) | Oui |  |  |
| `empreinte` | CHAR(64) | Non |  | SHA-256(ligne ∥ empreinte précédente) : chaînage |

### `journal_connexion`

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `utilisateur_id` | BIGINT UNSIGNED | Oui |  |  |
| `identifiant_saisi_hash` | CHAR(64) | Oui |  | Haché si le compte n'existe pas |
| `methode` | VARCHAR(5) | Non |  |  |
| `succes` | TINYINT(1) | Non |  |  |
| `ip` | VARCHAR(45) | Oui |  |  |
| `agent` | VARCHAR(255) | Oui |  |  |

### `evenement_securite`

RP-05

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Oui |  |  |
| `utilisateur_id` | BIGINT UNSIGNED | Oui |  |  |
| `type_evenement` | VARCHAR(30) | Non |  |  |
| `gravite` | VARCHAR(8) | Non |  |  |
| `details` | JSON | Oui |  |  |
| `traite` | TINYINT(1) | Non | 0 |  |

### `historique_modification`

Historique des modifications sensibles (notes, tarifs, rôles)

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Oui |  |  |
| `table_nom` | VARCHAR(64) | Non |  |  |
| `ligne_id` | BIGINT UNSIGNED | Non |  |  |
| `acteur_id` | BIGINT UNSIGNED | Oui |  |  |
| `avant` | JSON | Oui |  |  |
| `apres` | JSON | Oui |  |  |

### `outbox_evenement`

Outbox transactionnelle : synchronisation fiable vers OpenSearch et notifications

| Colonne | Type | Null | Défaut | Description |
|---|---|---|---|---|
| `etablissement_id` | BIGINT UNSIGNED | Oui |  |  |
| `type_evenement` | VARCHAR(60) | Non |  |  |
| `agregat_type` | VARCHAR(40) | Non |  |  |
| `agregat_id` | BIGINT UNSIGNED | Non |  |  |
| `charge_utile` | JSON | Non |  |  |
| `tentatives` | SMALLINT UNSIGNED | Non | 0 |  |
| `traite_le` | DATETIME(6) | Oui |  |  |

## Tables prévues en V2 (exigences de priorité C)

| Table | Exigence | Description |
|---|---|---|
| `abonnement` | F-93 | Formule (mensuel/annuel), type (individuel, famille, établissement), période, statut, transaction |
| `abonnement_entree` | F-93 | Entrées du catalogue couvertes par un abonnement |
| `code_promotionnel` | F-94 | Code, remise (taux ou montant), public éligible (boursiers, enseignants, partenaires), validité, quota |
| `repartition_revenu` | F-98 | Parts auteur / établissement / plateforme (DECIMAL, somme = 100), relevé mensuel par auteur |
| `recommandation`, `analyse_competence` | F-42, PM §7.4 | Produits de la couche IA, toujours liés à un `traitement_ia` |