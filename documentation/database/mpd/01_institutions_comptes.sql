-- =============================================================================
-- Fichier 01 : structures institutionnelles, référentiels, utilisateurs, habilitations
-- =============================================================================

-- ---------- Données globales -------------------------------------------------

CREATE TABLE pays (
  id            BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  code_iso      CHAR(2)      NOT NULL COMMENT 'Code ISO 3166-1 alpha-2',
  nom           VARCHAR(100) NOT NULL COMMENT 'Nom du pays',
  devise        CHAR(3)      NOT NULL DEFAULT 'XOF' COMMENT 'Devise ISO 4217 par défaut',
  langue_defaut VARCHAR(10)  NOT NULL DEFAULT 'fr' COMMENT 'Langue par défaut (BCP 47)',
  UNIQUE KEY uq_pays_code (code_iso)
) ENGINE=InnoDB COMMENT='Pays (systèmes éducatifs paramétrables)';

CREATE TABLE region (
  id      BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  pays_id BIGINT UNSIGNED NOT NULL COMMENT 'Pays',
  code    VARCHAR(20)  NOT NULL COMMENT 'Code administratif',
  nom     VARCHAR(100) NOT NULL COMMENT 'Nom de la région',
  UNIQUE KEY uq_region (pays_id, code),
  CONSTRAINT fk_region_pays FOREIGN KEY (pays_id) REFERENCES pays (id)
) ENGINE=InnoDB COMMENT='Régions administratives';

CREATE TABLE type_etablissement (
  id                  BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  code                VARCHAR(30)  NOT NULL COMMENT 'Code (ECOLE, COLLEGE, LYCEE, UNIVERSITE, CENTRE_FP...)',
  libelle             VARCHAR(100) NOT NULL COMMENT 'Libellé',
  ordre_enseignement  VARCHAR(20)  NOT NULL COMMENT 'PRIMAIRE, MOYEN, SECONDAIRE, SUPERIEUR, PRO, MIXTE',
  UNIQUE KEY uq_type_etab_code (code),
  CONSTRAINT ck_type_etab_ordre CHECK (ordre_enseignement IN ('PRIMAIRE','MOYEN','SECONDAIRE','SUPERIEUR','PRO','MIXTE'))
) ENGINE=InnoDB COMMENT='Types d''établissements';

CREATE TABLE etablissement (
  id                    BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  uuid                  UUID         NOT NULL COMMENT 'Identifiant exposé (en-tête X-Etablissement)',
  type_etablissement_id BIGINT UNSIGNED NOT NULL COMMENT 'Type',
  region_id             BIGINT UNSIGNED NOT NULL COMMENT 'Région',
  nom                   VARCHAR(255) NOT NULL COMMENT 'Nom officiel',
  sigle                 VARCHAR(30)  NULL COMMENT 'Sigle (UASZ, UADB...)',
  code_officiel         VARCHAR(50)  NULL COMMENT 'Code ministériel',
  logo_objet            VARCHAR(255) NULL COMMENT 'Clé de l''objet logo dans le stockage',
  langue_defaut         VARCHAR(10)  NOT NULL DEFAULT 'fr' COMMENT 'Langue par défaut de l''interface',
  fuseau_horaire        VARCHAR(50)  NOT NULL DEFAULT 'Africa/Dakar' COMMENT 'Fuseau horaire',
  devise                CHAR(3)      NOT NULL DEFAULT 'XOF' COMMENT 'Devise de tarification',
  theme                 JSON         NULL COMMENT 'Couleurs et identité visuelle',
  actif                 TINYINT(1)   NOT NULL DEFAULT 1 COMMENT 'Établissement actif',
  cree_le               DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  modifie_le            DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_etablissement_uuid (uuid),
  UNIQUE KEY uq_etablissement_code (code_officiel),
  CONSTRAINT fk_etab_type   FOREIGN KEY (type_etablissement_id) REFERENCES type_etablissement (id),
  CONSTRAINT fk_etab_region FOREIGN KEY (region_id) REFERENCES region (id),
  CONSTRAINT ck_etab_theme  CHECK (theme IS NULL OR JSON_VALID(theme))
) ENGINE=InnoDB COMMENT='Établissements (tenants)';

CREATE TABLE parametre_institutionnel (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NULL COMMENT 'NULL = valeur par défaut de la plateforme',
  cle              VARCHAR(100) NOT NULL COMMENT 'Ex. fichier.taille_max_mo, validation.delai_jours',
  valeur           JSON         NOT NULL COMMENT 'Valeur typée',
  modifie_par_id   BIGINT UNSIGNED NULL COMMENT 'Dernier auteur de la modification',
  modifie_le       DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_parametre (etablissement_id, cle),
  CONSTRAINT fk_param_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT ck_param_json CHECK (JSON_VALID(valeur))
) ENGINE=InnoDB COMMENT='Paramètres institutionnels (clé/valeur)';
-- Remarque : MariaDB considère les NULL comme distincts dans un index UNIQUE ;
-- l'unicité des valeurs par défaut (etablissement_id NULL) est garantie par le service.

CREATE TABLE referentiel_pedagogique (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  pays_id          BIGINT UNSIGNED NOT NULL COMMENT 'Pays du référentiel',
  etablissement_id BIGINT UNSIGNED NULL COMMENT 'NULL = national ; sinon extension locale',
  nom              VARCHAR(255) NOT NULL COMMENT 'Ex. Curriculum de l''éducation de base',
  ordre_enseignement VARCHAR(20) NOT NULL COMMENT 'PRIMAIRE, MOYEN, SECONDAIRE, SUPERIEUR, PRO',
  version          VARCHAR(30)  NOT NULL COMMENT 'Version officielle',
  actif            TINYINT(1)   NOT NULL DEFAULT 1,
  CONSTRAINT fk_ref_pays FOREIGN KEY (pays_id) REFERENCES pays (id),
  CONSTRAINT fk_ref_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id)
) ENGINE=InnoDB COMMENT='Programmes officiels, maquettes, référentiels de compétences';

CREATE TABLE discipline (
  id             BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  referentiel_id BIGINT UNSIGNED NOT NULL COMMENT 'Référentiel d''appartenance',
  code           VARCHAR(30)  NOT NULL,
  nom            VARCHAR(150) NOT NULL COMMENT 'Ex. Mathématiques, Informatique',
  UNIQUE KEY uq_discipline (referentiel_id, code),
  CONSTRAINT fk_discipline_ref FOREIGN KEY (referentiel_id) REFERENCES referentiel_pedagogique (id)
) ENGINE=InnoDB COMMENT='Disciplines';

CREATE TABLE competence (
  id             BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  referentiel_id BIGINT UNSIGNED NOT NULL,
  parent_id      BIGINT UNSIGNED NULL COMMENT 'Compétence parente (arborescence)',
  code           VARCHAR(50)  NOT NULL,
  libelle        VARCHAR(500) NOT NULL,
  UNIQUE KEY uq_competence (referentiel_id, code),
  CONSTRAINT fk_comp_ref    FOREIGN KEY (referentiel_id) REFERENCES referentiel_pedagogique (id),
  CONSTRAINT fk_comp_parent FOREIGN KEY (parent_id) REFERENCES competence (id)
) ENGINE=InnoDB COMMENT='Compétences (curriculum par compétences, acquis d''apprentissage)';

CREATE TABLE licence (
  id      BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  code    VARCHAR(50)  NOT NULL COMMENT 'CC-BY-4.0, CC-BY-NC-SA-4.0, INTERNE...',
  libelle VARCHAR(255) NOT NULL,
  url     VARCHAR(500) NULL,
  autorise_commerce TINYINT(1) NOT NULL DEFAULT 0 COMMENT 'Compatible avec une vente',
  UNIQUE KEY uq_licence_code (code)
) ENGINE=InnoDB COMMENT='Licences';

-- ---------- Utilisateurs et habilitations ------------------------------------

CREATE TABLE utilisateur (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  uuid             UUID         NOT NULL,
  email            VARCHAR(254) NULL COMMENT 'Identifiant de connexion (unique)',
  telephone        VARCHAR(20)  NULL COMMENT 'Format E.164',
  nom              VARCHAR(150) NOT NULL,
  prenoms          VARCHAR(150) NOT NULL,
  date_naissance   DATE         NULL COMMENT 'Nécessaire pour la règle des mineurs',
  langue           VARCHAR(10)  NOT NULL DEFAULT 'fr',
  password         VARCHAR(255) NOT NULL COMMENT 'Hachage Argon2id (format Django)',
  totp_secret_chiffre VARBINARY(255) NULL COMMENT 'Secret TOTP chiffré',
  totp_actif       TINYINT(1)   NOT NULL DEFAULT 0,
  is_active        TINYINT(1)   NOT NULL DEFAULT 1,
  is_platform_admin TINYINT(1)  NOT NULL DEFAULT 0 COMMENT 'Administrateur plateforme (aucun accès au contenu confidentiel)',
  derniere_connexion DATETIME(6) NULL,
  cree_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_utilisateur_uuid (uuid),
  UNIQUE KEY uq_utilisateur_email (email),
  UNIQUE KEY uq_utilisateur_tel (telephone),
  CONSTRAINT ck_utilisateur_contact CHECK (email IS NOT NULL OR telephone IS NOT NULL)
) ENGINE=InnoDB COMMENT='Comptes (un compte unique, plusieurs établissements)';

CREATE TABLE role (
  id        BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  code      VARCHAR(40)  NOT NULL COMMENT 'ADMIN_PLATEFORME, ADMIN_ETAB, VALIDEUR, ENSEIGNANT, CO_AUTEUR, APPRENANT, PARENT, DOCUMENTALISTE, GESTIONNAIRE_FINANCIER',
  libelle   VARCHAR(100) NOT NULL,
  exige_2fa TINYINT(1)   NOT NULL DEFAULT 0 COMMENT 'RG-40',
  systeme   TINYINT(1)   NOT NULL DEFAULT 1 COMMENT 'Rôle livré (non supprimable)',
  UNIQUE KEY uq_role_code (code)
) ENGINE=InnoDB COMMENT='Rôles (9 profils du CDC)';

CREATE TABLE permission (
  id          BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  code        VARCHAR(100) NOT NULL COMMENT 'Ex. document.publier',
  description VARCHAR(255) NOT NULL,
  UNIQUE KEY uq_permission_code (code)
) ENGINE=InnoDB;

CREATE TABLE role_permission (
  role_id       BIGINT UNSIGNED NOT NULL,
  permission_id BIGINT UNSIGNED NOT NULL,
  PRIMARY KEY (role_id, permission_id),
  CONSTRAINT fk_rp_role FOREIGN KEY (role_id) REFERENCES role (id),
  CONSTRAINT fk_rp_perm FOREIGN KEY (permission_id) REFERENCES permission (id)
) ENGINE=InnoDB;

CREATE TABLE appartenance_etablissement (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  utilisateur_id   BIGINT UNSIGNED NOT NULL,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  statut           VARCHAR(15)  NOT NULL DEFAULT 'ACTIVE',
  date_debut       DATE         NOT NULL,
  date_fin         DATE         NULL,
  matricule        VARCHAR(50)  NULL COMMENT 'Matricule local (élève, étudiant, agent)',
  UNIQUE KEY uq_appartenance (utilisateur_id, etablissement_id),
  KEY ix_appartenance_etab (etablissement_id, statut),
  CONSTRAINT fk_app_user FOREIGN KEY (utilisateur_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_app_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT ck_app_statut CHECK (statut IN ('ACTIVE','SUSPENDUE','CLOSE')),
  CONSTRAINT ck_app_dates  CHECK (date_fin IS NULL OR date_fin >= date_debut)
) ENGINE=InnoDB COMMENT='Rattachement d''un compte à un établissement (RG-04)';

CREATE TABLE affectation_role (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NULL COMMENT 'NULL pour un rôle de plateforme',
  utilisateur_id   BIGINT UNSIGNED NOT NULL,
  role_id          BIGINT UNSIGNED NOT NULL,
  type_perimetre   VARCHAR(15)  NOT NULL DEFAULT 'ETABLISSEMENT',
  perimetre_id     BIGINT UNSIGNED NULL COMMENT 'Identifiant de la structure (cible_pedagogique, departement, discipline)',
  date_debut       DATE         NOT NULL,
  date_fin         DATE         NULL,
  attribue_par_id  BIGINT UNSIGNED NULL,
  UNIQUE KEY uq_affectation_role (utilisateur_id, role_id, etablissement_id, type_perimetre, perimetre_id),
  KEY ix_affrole_etab (etablissement_id, role_id),
  CONSTRAINT fk_ar_user FOREIGN KEY (utilisateur_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_ar_role FOREIGN KEY (role_id) REFERENCES role (id),
  CONSTRAINT fk_ar_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT ck_ar_perimetre CHECK (type_perimetre IN ('PLATEFORME','ETABLISSEMENT','DEPARTEMENT','FILIERE','CLASSE','DISCIPLINE','UE','EC')),
  CONSTRAINT ck_ar_perimetre_id CHECK (type_perimetre IN ('PLATEFORME','ETABLISSEMENT') OR perimetre_id IS NOT NULL)
) ENGINE=InnoDB COMMENT='RBAC : rôle d''un utilisateur dans un périmètre (RG-01, RG-02)';

CREATE TABLE consentement (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  concerne_id      BIGINT UNSIGNED NOT NULL COMMENT 'Personne concernée (souvent un mineur)',
  donne_par_id     BIGINT UNSIGNED NULL COMMENT 'Parent ou tuteur, ou la personne elle-même',
  finalite         VARCHAR(60)  NOT NULL COMMENT 'Ex. TRAITEMENT_DONNEES, IA_CORRECTION, ACHAT',
  version_texte    VARCHAR(20)  NOT NULL COMMENT 'Version du texte d''information présenté',
  accorde          TINYINT(1)   NOT NULL,
  date_decision    DATETIME(6)  NOT NULL,
  preuve_objet     VARCHAR(255) NULL COMMENT 'Pièce justificative (consentement papier)',
  KEY ix_consentement (etablissement_id, concerne_id, finalite),
  CONSTRAINT fk_cons_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_cons_concerne FOREIGN KEY (concerne_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_cons_donne FOREIGN KEY (donne_par_id) REFERENCES utilisateur (id)
) ENGINE=InnoDB COMMENT='Consentements horodatés (loi 2008-12, mineurs) ; historisés, jamais modifiés';

-- ---------- Structures pédagogiques locales ----------------------------------

CREATE TABLE annee_academique (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  libelle          VARCHAR(20)  NOT NULL COMMENT 'Ex. 2025-2026',
  date_debut       DATE         NOT NULL,
  date_fin         DATE         NOT NULL,
  statut           VARCHAR(10)  NOT NULL DEFAULT 'OUVERTE',
  UNIQUE KEY uq_annee (etablissement_id, libelle),
  UNIQUE KEY uq_annee_etab_id (etablissement_id, id),
  CONSTRAINT fk_annee_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT ck_annee_dates CHECK (date_fin > date_debut),
  CONSTRAINT ck_annee_statut CHECK (statut IN ('PREPARATION','OUVERTE','CLOTUREE'))
) ENGINE=InnoDB COMMENT='Années scolaires ou universitaires';

CREATE TABLE cycle (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  code             VARCHAR(30)  NOT NULL COMMENT 'Ex. ELEMENTAIRE, MOYEN, LICENCE, MASTER',
  libelle          VARCHAR(100) NOT NULL,
  UNIQUE KEY uq_cycle (etablissement_id, code),
  CONSTRAINT fk_cycle_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id)
) ENGINE=InnoDB;

CREATE TABLE niveau (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  cycle_id         BIGINT UNSIGNED NOT NULL,
  code             VARCHAR(20)  NOT NULL COMMENT 'CI, CP, ..., 6E, ..., TLE, L1, M1...',
  libelle          VARCHAR(100) NOT NULL,
  rang             SMALLINT     NOT NULL,
  UNIQUE KEY uq_niveau (etablissement_id, code),
  CONSTRAINT fk_niveau_etab  FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_niveau_cycle FOREIGN KEY (cycle_id) REFERENCES cycle (id)
) ENGINE=InnoDB;

CREATE TABLE chapitre (
  id             BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  discipline_id  BIGINT UNSIGNED NOT NULL,
  niveau_code    VARCHAR(20)  NULL COMMENT 'Niveau du programme officiel (code commun)',
  etablissement_id BIGINT UNSIGNED NULL COMMENT 'NULL = programme officiel ; sinon chapitre local',
  titre          VARCHAR(255) NOT NULL,
  rang           SMALLINT     NOT NULL DEFAULT 0,
  KEY ix_chapitre (discipline_id, niveau_code, rang),
  CONSTRAINT fk_chapitre_disc FOREIGN KEY (discipline_id) REFERENCES discipline (id),
  CONSTRAINT fk_chapitre_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id)
) ENGINE=InnoDB COMMENT='Chapitres du programme';

CREATE TABLE chapitre_competence (
  chapitre_id   BIGINT UNSIGNED NOT NULL,
  competence_id BIGINT UNSIGNED NOT NULL,
  PRIMARY KEY (chapitre_id, competence_id),
  CONSTRAINT fk_cc_chap FOREIGN KEY (chapitre_id) REFERENCES chapitre (id),
  CONSTRAINT fk_cc_comp FOREIGN KEY (competence_id) REFERENCES competence (id)
) ENGINE=InnoDB;

-- Supertype de toute cible de publication, d'affectation ou de rattachement.
-- Permet des clés étrangères réelles là où un lien polymorphe (type, id) n'en permettrait pas.
CREATE TABLE cible_pedagogique (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  type_cible       VARCHAR(15)  NOT NULL,
  libelle          VARCHAR(255) NOT NULL COMMENT 'Libellé dénormalisé pour l''affichage',
  annee_id         BIGINT UNSIGNED NULL COMMENT 'Année (classes, groupes) ; NULL pour UE/EC pérennes',
  UNIQUE KEY uq_cible_etab_id (etablissement_id, id),
  KEY ix_cible_type (etablissement_id, type_cible),
  CONSTRAINT fk_cible_etab  FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_cible_annee FOREIGN KEY (annee_id) REFERENCES annee_academique (id),
  CONSTRAINT ck_cible_type CHECK (type_cible IN ('CLASSE','GROUPE','FILIERE','FORMATION','UE','EC'))
) ENGINE=InnoDB COMMENT='Cible pédagogique (supertype : classe, groupe, filière, formation, UE, EC)';

CREATE TABLE serie (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  code             VARCHAR(10) NOT NULL COMMENT 'L1, L2, S1, S2, T1... (secondaire)',
  libelle          VARCHAR(100) NOT NULL,
  UNIQUE KEY uq_serie (etablissement_id, code),
  CONSTRAINT fk_serie_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id)
) ENGINE=InnoDB;

CREATE TABLE classe (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  cible_id         BIGINT UNSIGNED NOT NULL,
  annee_id         BIGINT UNSIGNED NOT NULL,
  niveau_id        BIGINT UNSIGNED NOT NULL,
  serie_id         BIGINT UNSIGNED NULL,
  libelle          VARCHAR(50)  NOT NULL COMMENT 'Ex. CM2 A, 2nde S2',
  UNIQUE KEY uq_classe (etablissement_id, annee_id, libelle),
  UNIQUE KEY uq_classe_cible (cible_id),
  CONSTRAINT fk_classe_etab   FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_classe_cible  FOREIGN KEY (etablissement_id, cible_id) REFERENCES cible_pedagogique (etablissement_id, id),
  CONSTRAINT fk_classe_annee  FOREIGN KEY (etablissement_id, annee_id) REFERENCES annee_academique (etablissement_id, id),
  CONSTRAINT fk_classe_niveau FOREIGN KEY (niveau_id) REFERENCES niveau (id),
  CONSTRAINT fk_classe_serie  FOREIGN KEY (serie_id) REFERENCES serie (id)
) ENGINE=InnoDB;

CREATE TABLE departement (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  nom              VARCHAR(150) NOT NULL,
  responsable_id   BIGINT UNSIGNED NULL COMMENT 'Chef de département',
  UNIQUE KEY uq_departement (etablissement_id, nom),
  CONSTRAINT fk_dept_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_dept_resp FOREIGN KEY (responsable_id) REFERENCES utilisateur (id)
) ENGINE=InnoDB;

CREATE TABLE filiere (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  cible_id         BIGINT UNSIGNED NOT NULL,
  departement_id   BIGINT UNSIGNED NOT NULL,
  nom              VARCHAR(150) NOT NULL,
  UNIQUE KEY uq_filiere_cible (cible_id),
  CONSTRAINT fk_fil_etab  FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_fil_cible FOREIGN KEY (etablissement_id, cible_id) REFERENCES cible_pedagogique (etablissement_id, id),
  CONSTRAINT fk_fil_dept  FOREIGN KEY (departement_id) REFERENCES departement (id)
) ENGINE=InnoDB;

CREATE TABLE formation (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  cible_id         BIGINT UNSIGNED NOT NULL,
  filiere_id       BIGINT UNSIGNED NOT NULL,
  intitule         VARCHAR(255) NOT NULL COMMENT 'Ex. Master MIO',
  grade            VARCHAR(10)  NOT NULL,
  UNIQUE KEY uq_formation_cible (cible_id),
  CONSTRAINT fk_form_etab  FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_form_cible FOREIGN KEY (etablissement_id, cible_id) REFERENCES cible_pedagogique (etablissement_id, id),
  CONSTRAINT fk_form_fil   FOREIGN KEY (filiere_id) REFERENCES filiere (id),
  CONSTRAINT ck_form_grade CHECK (grade IN ('LICENCE','MASTER','DOCTORAT','PRO'))
) ENGINE=InnoDB;

CREATE TABLE semestre (
  id           BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  formation_id BIGINT UNSIGNED NOT NULL,
  numero       TINYINT UNSIGNED NOT NULL,
  UNIQUE KEY uq_semestre (formation_id, numero),
  CONSTRAINT fk_sem_form FOREIGN KEY (formation_id) REFERENCES formation (id),
  CONSTRAINT ck_sem_num CHECK (numero BETWEEN 1 AND 12)
) ENGINE=InnoDB;

CREATE TABLE unite_enseignement (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  cible_id         BIGINT UNSIGNED NOT NULL,
  semestre_id      BIGINT UNSIGNED NOT NULL,
  code             VARCHAR(30)  NOT NULL,
  intitule         VARCHAR(255) NOT NULL,
  credits_ects     DECIMAL(4,1) NOT NULL,
  responsable_id   BIGINT UNSIGNED NULL COMMENT 'Responsable d''UE (valideur potentiel)',
  UNIQUE KEY uq_ue (etablissement_id, code),
  UNIQUE KEY uq_ue_cible (cible_id),
  CONSTRAINT fk_ue_etab  FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_ue_cible FOREIGN KEY (etablissement_id, cible_id) REFERENCES cible_pedagogique (etablissement_id, id),
  CONSTRAINT fk_ue_sem   FOREIGN KEY (semestre_id) REFERENCES semestre (id),
  CONSTRAINT fk_ue_resp  FOREIGN KEY (responsable_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_ue_credits CHECK (credits_ects > 0 AND credits_ects <= 60)
) ENGINE=InnoDB COMMENT='Unités d''enseignement (LMD)';

CREATE TABLE element_constitutif (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  cible_id         BIGINT UNSIGNED NOT NULL,
  ue_id            BIGINT UNSIGNED NOT NULL,
  discipline_id    BIGINT UNSIGNED NULL,
  code             VARCHAR(30)  NOT NULL,
  intitule         VARCHAR(255) NOT NULL,
  credits_ects     DECIMAL(4,1) NULL,
  volume_horaire   SMALLINT UNSIGNED NULL COMMENT 'Heures (CM+TD+TP)',
  UNIQUE KEY uq_ec (etablissement_id, code),
  UNIQUE KEY uq_ec_cible (cible_id),
  CONSTRAINT fk_ec_etab  FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_ec_cible FOREIGN KEY (etablissement_id, cible_id) REFERENCES cible_pedagogique (etablissement_id, id),
  CONSTRAINT fk_ec_ue    FOREIGN KEY (ue_id) REFERENCES unite_enseignement (id),
  CONSTRAINT fk_ec_disc  FOREIGN KEY (discipline_id) REFERENCES discipline (id)
) ENGINE=InnoDB COMMENT='Éléments constitutifs (LMD)';

CREATE TABLE groupe_apprenants (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  cible_id         BIGINT UNSIGNED NOT NULL,
  parent_cible_id  BIGINT UNSIGNED NULL COMMENT 'Classe ou EC de rattachement',
  nom              VARCHAR(100) NOT NULL,
  type_groupe      VARCHAR(10)  NOT NULL DEFAULT 'LIBRE',
  UNIQUE KEY uq_groupe_cible (cible_id),
  CONSTRAINT fk_grp_etab   FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_grp_cible  FOREIGN KEY (etablissement_id, cible_id) REFERENCES cible_pedagogique (etablissement_id, id),
  CONSTRAINT fk_grp_parent FOREIGN KEY (etablissement_id, parent_cible_id) REFERENCES cible_pedagogique (etablissement_id, id),
  CONSTRAINT ck_grp_type CHECK (type_groupe IN ('TD','TP','LIBRE'))
) ENGINE=InnoDB COMMENT='Groupes (CDC F-60 : « publier pour un groupe »)';

CREATE TABLE affectation_enseignant (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  enseignant_id    BIGINT UNSIGNED NOT NULL,
  annee_id         BIGINT UNSIGNED NOT NULL,
  cible_id         BIGINT UNSIGNED NOT NULL,
  discipline_id    BIGINT UNSIGNED NULL,
  UNIQUE KEY uq_aff_ens (enseignant_id, annee_id, cible_id, discipline_id),
  KEY ix_aff_ens_cible (etablissement_id, cible_id),
  CONSTRAINT fk_ae_etab  FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_ae_user  FOREIGN KEY (enseignant_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_ae_annee FOREIGN KEY (etablissement_id, annee_id) REFERENCES annee_academique (etablissement_id, id),
  CONSTRAINT fk_ae_cible FOREIGN KEY (etablissement_id, cible_id) REFERENCES cible_pedagogique (etablissement_id, id),
  CONSTRAINT fk_ae_disc  FOREIGN KEY (discipline_id) REFERENCES discipline (id)
) ENGINE=InnoDB COMMENT='F-05 : affectation d''un enseignant à une classe, une UE/EC, une discipline';

CREATE TABLE rattachement_apprenant (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  apprenant_id     BIGINT UNSIGNED NOT NULL,
  annee_id         BIGINT UNSIGNED NOT NULL,
  cible_id         BIGINT UNSIGNED NOT NULL,
  source           VARCHAR(10)  NOT NULL DEFAULT 'SAISIE',
  UNIQUE KEY uq_ratt_app (apprenant_id, annee_id, cible_id),
  KEY ix_ratt_cible (etablissement_id, cible_id),
  CONSTRAINT fk_ra_etab  FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_ra_user  FOREIGN KEY (apprenant_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_ra_annee FOREIGN KEY (etablissement_id, annee_id) REFERENCES annee_academique (etablissement_id, id),
  CONSTRAINT fk_ra_cible FOREIGN KEY (etablissement_id, cible_id) REFERENCES cible_pedagogique (etablissement_id, id),
  CONSTRAINT ck_ra_source CHECK (source IN ('SAISIE','IMPORT','SYNCHRO'))
) ENGINE=InnoDB COMMENT='Inscription pédagogique (importée ou synchronisée, pas une scolarité)';

CREATE TABLE rattachement_parent (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  parent_id        BIGINT UNSIGNED NOT NULL,
  apprenant_id     BIGINT UNSIGNED NOT NULL,
  lien             VARCHAR(10)  NOT NULL,
  verifie          TINYINT(1)   NOT NULL DEFAULT 0 COMMENT 'Lien vérifié par l''établissement',
  UNIQUE KEY uq_ratt_parent (parent_id, apprenant_id, etablissement_id),
  CONSTRAINT fk_rp_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_rp_parent FOREIGN KEY (parent_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_rp_app FOREIGN KEY (apprenant_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_rp_lien CHECK (lien IN ('PERE','MERE','TUTEUR','AUTRE')),
  CONSTRAINT ck_rp_distinct CHECK (parent_id <> apprenant_id)
) ENGINE=InnoDB;
