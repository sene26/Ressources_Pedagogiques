-- =============================================================================
-- Fichier 02 : gestion documentaire, fichiers, workflow, partage, publication
-- =============================================================================

CREATE TABLE type_document (
  id                 BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  code               VARCHAR(50)  NOT NULL COMMENT 'Ex. FICHE_PREPARATION, SYLLABUS_UE, SUJET_EXAMEN_S1',
  libelle            VARCHAR(150) NOT NULL,
  ordre_enseignement VARCHAR(20)  NOT NULL COMMENT 'TOUS, PRIMAIRE, MOYEN_SECONDAIRE, SUPERIEUR',
  sensible           TINYINT(1)   NOT NULL DEFAULT 0 COMMENT '1 = sujet ou corrigé : branche Verrouillé, invendable avant l''épreuve',
  UNIQUE KEY uq_type_document_code (code),
  CONSTRAINT ck_typedoc_ordre CHECK (ordre_enseignement IN ('TOUS','PRIMAIRE','MOYEN_SECONDAIRE','SUPERIEUR'))
) ENGINE=InnoDB COMMENT='Typologie du CDC §3';

CREATE TABLE modele_document (
  id                BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id  BIGINT UNSIGNED NULL COMMENT 'NULL = modèle national',
  type_document_id  BIGINT UNSIGNED NOT NULL,
  nom               VARCHAR(255) NOT NULL,
  structure         JSON         NOT NULL COMMENT 'Squelette Tiptap (sections pré-remplies)',
  entete            JSON         NOT NULL COMMENT 'Gabarit de l''entête institutionnel (F-12)',
  champs_imposes    JSON         NULL COMMENT 'Métadonnées imposées ou pré-remplies',
  actif             TINYINT(1)   NOT NULL DEFAULT 1,
  CONSTRAINT fk_modele_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_modele_type FOREIGN KEY (type_document_id) REFERENCES type_document (id),
  CONSTRAINT ck_modele_json CHECK (JSON_VALID(structure) AND JSON_VALID(entete) AND (champs_imposes IS NULL OR JSON_VALID(champs_imposes)))
) ENGINE=InnoDB COMMENT='Modèles administrables sans code (F-11)';

CREATE TABLE document (
  id                  BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  uuid                UUID         NOT NULL,
  etablissement_id    BIGINT UNSIGNED NOT NULL,
  type_document_id    BIGINT UNSIGNED NOT NULL,
  modele_id           BIGINT UNSIGNED NULL,
  annee_id            BIGINT UNSIGNED NOT NULL COMMENT 'Année scolaire ou universitaire (annexe 9.1)',
  niveau_id           BIGINT UNSIGNED NULL COMMENT 'Niveau / cycle',
  cible_id            BIGINT UNSIGNED NULL COMMENT 'Classe, filière ou UE/EC de rattachement',
  discipline_id       BIGINT UNSIGNED NOT NULL,
  licence_id          BIGINT UNSIGNED NOT NULL,
  origine_id          BIGINT UNSIGNED NULL COMMENT 'Document d''origine (reconduction ou réutilisation)',
  titre               VARCHAR(500) NOT NULL,
  statut              VARCHAR(12)  NOT NULL DEFAULT 'BROUILLON',
  confidentialite     VARCHAR(12)  NOT NULL DEFAULT 'INTERNE',
  personnel           TINYINT(1)   NOT NULL DEFAULT 0 COMMENT 'Document personnel non diffusé : circuit désactivé',
  langue              VARCHAR(10)  NOT NULL DEFAULT 'fr' COMMENT 'BCP 47 : fr, en, wo, ff, srr, dyo, ar...',
  duree_minutes       INT UNSIGNED NULL COMMENT 'Durée / volume horaire (facultatif)',
  prerequis           TEXT         NULL,
  metadonnees_ext     JSON         NULL COMMENT 'Métadonnées complémentaires LOM / Dublin Core',
  version_courante_id BIGINT UNSIGNED NULL COMMENT 'Version de travail',
  version_publiee_id  BIGINT UNSIGNED NULL COMMENT 'Version visible des destinataires',
  date_epreuve        DATETIME(6)  NULL COMMENT 'Sujets d''examen : fin du verrouillage',
  cree_par_id         BIGINT UNSIGNED NOT NULL,
  cree_le             DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  modifie_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_document_uuid (uuid),
  UNIQUE KEY uq_document_etab_id (etablissement_id, id),
  KEY ix_document_liste (etablissement_id, statut, discipline_id, annee_id),
  KEY ix_document_type (etablissement_id, type_document_id),
  CONSTRAINT fk_doc_etab    FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_doc_type    FOREIGN KEY (type_document_id) REFERENCES type_document (id),
  CONSTRAINT fk_doc_modele  FOREIGN KEY (modele_id) REFERENCES modele_document (id),
  CONSTRAINT fk_doc_annee   FOREIGN KEY (etablissement_id, annee_id) REFERENCES annee_academique (etablissement_id, id),
  CONSTRAINT fk_doc_niveau  FOREIGN KEY (niveau_id) REFERENCES niveau (id),
  CONSTRAINT fk_doc_cible   FOREIGN KEY (etablissement_id, cible_id) REFERENCES cible_pedagogique (etablissement_id, id),
  CONSTRAINT fk_doc_disc    FOREIGN KEY (discipline_id) REFERENCES discipline (id),
  CONSTRAINT fk_doc_licence FOREIGN KEY (licence_id) REFERENCES licence (id),
  CONSTRAINT fk_doc_origine FOREIGN KEY (origine_id) REFERENCES document (id),
  CONSTRAINT fk_doc_auteur  FOREIGN KEY (cree_par_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_doc_statut CHECK (statut IN ('BROUILLON','SOUMIS','A_REVISER','VALIDE','VERROUILLE','PUBLIE','ARCHIVE')),
  CONSTRAINT ck_doc_conf   CHECK (confidentialite IN ('PUBLIC','INTERNE','CONFIDENTIEL')),
  CONSTRAINT ck_doc_perso  CHECK (personnel = 0 OR statut IN ('BROUILLON','ARCHIVE')),
  CONSTRAINT ck_doc_ext    CHECK (metadonnees_ext IS NULL OR JSON_VALID(metadonnees_ext))
) ENGINE=InnoDB COMMENT='Documents pédagogiques ; métadonnées de l''annexe 9.1 portées en colonnes';

CREATE TABLE document_chapitre (
  document_id BIGINT UNSIGNED NOT NULL,
  chapitre_id BIGINT UNSIGNED NOT NULL,
  PRIMARY KEY (document_id, chapitre_id),
  KEY ix_dc_chapitre (chapitre_id),
  CONSTRAINT fk_dc_doc  FOREIGN KEY (document_id) REFERENCES document (id),
  CONSTRAINT fk_dc_chap FOREIGN KEY (chapitre_id) REFERENCES chapitre (id)
) ENGINE=InnoDB COMMENT='F-30 : un document couvre un ou plusieurs chapitres';

CREATE TABLE document_competence (
  document_id   BIGINT UNSIGNED NOT NULL,
  competence_id BIGINT UNSIGNED NOT NULL,
  PRIMARY KEY (document_id, competence_id),
  KEY ix_dcomp_comp (competence_id),
  CONSTRAINT fk_dcomp_doc  FOREIGN KEY (document_id) REFERENCES document (id),
  CONSTRAINT fk_dcomp_comp FOREIGN KEY (competence_id) REFERENCES competence (id)
) ENGINE=InnoDB;

CREATE TABLE auteur_document (
  id             BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  document_id    BIGINT UNSIGNED NOT NULL,
  utilisateur_id BIGINT UNSIGNED NOT NULL,
  role_auteur    VARCHAR(10)  NOT NULL DEFAULT 'AUTEUR',
  droit          VARCHAR(12)  NOT NULL DEFAULT 'MODIFICATION',
  consent_vente_le DATETIME(6) NULL COMMENT 'Consentement de l''auteur à la vente (RG-21)',
  UNIQUE KEY uq_auteur (document_id, utilisateur_id),
  KEY ix_auteur_user (utilisateur_id),
  CONSTRAINT fk_ad_doc  FOREIGN KEY (document_id) REFERENCES document (id),
  CONSTRAINT fk_ad_user FOREIGN KEY (utilisateur_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_ad_role  CHECK (role_auteur IN ('AUTEUR','CO_AUTEUR')),
  CONSTRAINT ck_ad_droit CHECK (droit IN ('LECTURE','COMMENTAIRE','MODIFICATION'))
) ENGINE=InnoDB COMMENT='Auteurs et co-auteurs (annexe 9.1 : auteur(s) obligatoire)';

CREATE TABLE version_document (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  document_id      BIGINT UNSIGNED NOT NULL,
  numero_majeur    SMALLINT UNSIGNED NOT NULL,
  numero_mineur    SMALLINT UNSIGNED NOT NULL,
  contenu          JSON         NULL COMMENT 'Contenu Tiptap (NULL si document purement importé)',
  empreinte_sha256 CHAR(64)     NULL COMMENT 'Calculée au gel',
  figee            TINYINT(1)   NOT NULL DEFAULT 0 COMMENT '1 dès la soumission : contenu immuable (RG-08)',
  origine_version_id BIGINT UNSIGNED NULL COMMENT 'Version restaurée (F-50)',
  revision         INT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'Compteur de verrou optimiste',
  commentaire      VARCHAR(500) NULL,
  auteur_id        BIGINT UNSIGNED NOT NULL,
  cree_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_version (document_id, numero_majeur, numero_mineur),
  UNIQUE KEY uq_version_etab_id (etablissement_id, id),
  CONSTRAINT fk_ver_doc_meme_etab FOREIGN KEY (etablissement_id, document_id) REFERENCES document (etablissement_id, id),
  CONSTRAINT fk_ver_origine FOREIGN KEY (origine_version_id) REFERENCES version_document (id),
  CONSTRAINT fk_ver_auteur  FOREIGN KEY (auteur_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_ver_contenu CHECK (contenu IS NULL OR JSON_VALID(contenu)),
  CONSTRAINT ck_ver_figee   CHECK (figee = 0 OR empreinte_sha256 IS NOT NULL)
) ENGINE=InnoDB COMMENT='Versions immuables une fois figées (F-50)';

ALTER TABLE document
  ADD CONSTRAINT fk_doc_version_courante FOREIGN KEY (version_courante_id) REFERENCES version_document (id),
  ADD CONSTRAINT fk_doc_version_publiee  FOREIGN KEY (version_publiee_id)  REFERENCES version_document (id);

CREATE TABLE fichier (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  uuid             UUID         NOT NULL,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  cle_objet        VARCHAR(500) NOT NULL COMMENT 't/{etab}/{domaine}/{uuid} — jamais le nom d''origine',
  nom_origine      VARCHAR(255) NOT NULL,
  type_mime        VARCHAR(150) NOT NULL COMMENT 'Type détecté sur le contenu, pas sur l''extension',
  taille_octets    BIGINT UNSIGNED NOT NULL,
  sha256           CHAR(64)     NULL,
  chiffre          TINYINT(1)   NOT NULL DEFAULT 0,
  cle_donnees_chiffree VARBINARY(512) NULL COMMENT 'DEK chiffrée par la clé maîtresse (fichiers confidentiels)',
  statut_analyse   VARCHAR(10)  NOT NULL DEFAULT 'EN_ATTENTE',
  apercu_objet     VARCHAR(500) NULL COMMENT 'PDF d''aperçu généré (F-21)',
  texte_extrait    LONGTEXT     NULL COMMENT 'Texte extrait / OCR (F-22) pour l''index',
  url_externe      VARCHAR(2000) NULL COMMENT 'Ressource externe (lien)',
  televerse_par_id BIGINT UNSIGNED NOT NULL,
  cree_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_fichier_uuid (uuid),
  UNIQUE KEY uq_fichier_etab_id (etablissement_id, id),
  KEY ix_fichier_sha (etablissement_id, sha256),
  CONSTRAINT fk_fic_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_fic_user FOREIGN KEY (televerse_par_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_fic_statut CHECK (statut_analyse IN ('EN_ATTENTE','SAIN','INFECTE','REJETE')),
  CONSTRAINT ck_fic_chiffre CHECK (chiffre = 0 OR cle_donnees_chiffree IS NOT NULL)
) ENGINE=InnoDB COMMENT='Références des objets stockés (le contenu est dans le stockage objet)';

CREATE TABLE version_fichier (
  version_id BIGINT UNSIGNED NOT NULL,
  fichier_id BIGINT UNSIGNED NOT NULL,
  rang       SMALLINT UNSIGNED NOT NULL DEFAULT 0,
  PRIMARY KEY (version_id, fichier_id),
  CONSTRAINT fk_vf_ver FOREIGN KEY (version_id) REFERENCES version_document (id),
  CONSTRAINT fk_vf_fic FOREIGN KEY (fichier_id) REFERENCES fichier (id)
) ENGINE=InnoDB;

CREATE TABLE mot_cle (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NULL COMMENT 'NULL = vocabulaire contrôlé national',
  libelle          VARCHAR(100) NOT NULL,
  controle         TINYINT(1)   NOT NULL DEFAULT 0 COMMENT '1 = taxonomie contrôlée (F-32)',
  UNIQUE KEY uq_mot_cle (etablissement_id, libelle),
  CONSTRAINT fk_mc_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id)
) ENGINE=InnoDB;

CREATE TABLE document_mot_cle (
  document_id BIGINT UNSIGNED NOT NULL,
  mot_cle_id  BIGINT UNSIGNED NOT NULL,
  PRIMARY KEY (document_id, mot_cle_id),
  CONSTRAINT fk_dmc_doc FOREIGN KEY (document_id) REFERENCES document (id),
  CONSTRAINT fk_dmc_mc  FOREIGN KEY (mot_cle_id) REFERENCES mot_cle (id)
) ENGINE=InnoDB;

-- ---------- Workflow -----------------------------------------------------------

CREATE TABLE workflow (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  type_document_id BIGINT UNSIGNED NOT NULL,
  nom              VARCHAR(150) NOT NULL,
  actif            TINYINT(1)   NOT NULL DEFAULT 1,
  KEY ix_workflow (etablissement_id, type_document_id, actif),
  CONSTRAINT fk_wf_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_wf_type FOREIGN KEY (type_document_id) REFERENCES type_document (id)
) ENGINE=InnoDB COMMENT='Circuit paramétrable par établissement et type (F-51)';

CREATE TABLE etape_workflow (
  id                BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  workflow_id       BIGINT UNSIGNED NOT NULL,
  rang              TINYINT UNSIGNED NOT NULL,
  nom               VARCHAR(150) NOT NULL COMMENT 'Ex. Chef de département, Comité pédagogique',
  delai_jours       SMALLINT UNSIGNED NOT NULL DEFAULT 7,
  regle_designation VARCHAR(12)  NOT NULL DEFAULT 'ROLE',
  role_id           BIGINT UNSIGNED NULL COMMENT 'Rôle valideur si désignation par rôle et périmètre',
  decision_requise  VARCHAR(8)   NOT NULL DEFAULT 'UN' COMMENT 'UN valideur suffit ou TOUS',
  UNIQUE KEY uq_etape (workflow_id, rang),
  CONSTRAINT fk_etape_wf   FOREIGN KEY (workflow_id) REFERENCES workflow (id),
  CONSTRAINT fk_etape_role FOREIGN KEY (role_id) REFERENCES role (id),
  CONSTRAINT ck_etape_regle CHECK (regle_designation IN ('ROLE','NOMINATIF')),
  CONSTRAINT ck_etape_decision CHECK (decision_requise IN ('UN','TOUS'))
) ENGINE=InnoDB;

CREATE TABLE designation_valideur (
  id             BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etape_id       BIGINT UNSIGNED NOT NULL,
  utilisateur_id BIGINT UNSIGNED NOT NULL,
  cible_id       BIGINT UNSIGNED NULL COMMENT 'Restreint la désignation à une cible',
  UNIQUE KEY uq_designation (etape_id, utilisateur_id, cible_id),
  CONSTRAINT fk_dv_etape FOREIGN KEY (etape_id) REFERENCES etape_workflow (id),
  CONSTRAINT fk_dv_user  FOREIGN KEY (utilisateur_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_dv_cible FOREIGN KEY (cible_id) REFERENCES cible_pedagogique (id)
) ENGINE=InnoDB;

CREATE TABLE validation (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  version_id       BIGINT UNSIGNED NOT NULL COMMENT 'Version figée examinée',
  etape_id         BIGINT UNSIGNED NOT NULL,
  valideur_id      BIGINT UNSIGNED NULL COMMENT 'Renseigné à la décision',
  decision         VARCHAR(10)  NOT NULL DEFAULT 'EN_ATTENTE',
  commentaire      TEXT         NULL,
  echeance         DATETIME(6)  NOT NULL,
  decide_le        DATETIME(6)  NULL,
  signature        CHAR(64)     NULL COMMENT 'SHA-256(empreinte version ∥ valideur ∥ horodatage)',
  KEY ix_validation_attente (etablissement_id, decision, echeance),
  CONSTRAINT fk_val_version FOREIGN KEY (etablissement_id, version_id) REFERENCES version_document (etablissement_id, id),
  CONSTRAINT fk_val_etape   FOREIGN KEY (etape_id) REFERENCES etape_workflow (id),
  CONSTRAINT fk_val_user    FOREIGN KEY (valideur_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_val_decision CHECK (decision IN ('EN_ATTENTE','VALIDE','A_REVISER','REJETE')),
  CONSTRAINT ck_val_commentaire CHECK (decision NOT IN ('A_REVISER','REJETE') OR (commentaire IS NOT NULL AND CHAR_LENGTH(TRIM(commentaire)) > 0)),
  CONSTRAINT ck_val_signature CHECK (decision <> 'VALIDE' OR (signature IS NOT NULL AND valideur_id IS NOT NULL AND decide_le IS NOT NULL))
) ENGINE=InnoDB COMMENT='Une ligne par passage dans une étape (RG-09, RG-10)';

CREATE TABLE commentaire_validation (
  id            BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  validation_id BIGINT UNSIGNED NOT NULL,
  auteur_id     BIGINT UNSIGNED NOT NULL,
  texte         TEXT         NOT NULL,
  ancrage       JSON         NULL COMMENT 'Position dans le document',
  cree_le       DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  CONSTRAINT fk_cv_val  FOREIGN KEY (validation_id) REFERENCES validation (id),
  CONSTRAINT fk_cv_user FOREIGN KEY (auteur_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_cv_json CHECK (ancrage IS NULL OR JSON_VALID(ancrage))
) ENGINE=InnoDB;

CREATE TABLE historique_statut (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  document_id      BIGINT UNSIGNED NOT NULL,
  version_id       BIGINT UNSIGNED NULL,
  de_statut        VARCHAR(12)  NULL,
  vers_statut      VARCHAR(12)  NOT NULL,
  acteur_id        BIGINT UNSIGNED NULL COMMENT 'NULL = système (planificateur)',
  motif            VARCHAR(500) NULL,
  cree_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  KEY ix_hist_doc (document_id, cree_le),
  CONSTRAINT fk_hs_doc  FOREIGN KEY (etablissement_id, document_id) REFERENCES document (etablissement_id, id),
  CONSTRAINT fk_hs_ver  FOREIGN KEY (version_id) REFERENCES version_document (id),
  CONSTRAINT fk_hs_user FOREIGN KEY (acteur_id) REFERENCES utilisateur (id)
) ENGINE=InnoDB COMMENT='Traçabilité des transitions (ajout seul)';

CREATE TABLE notification (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NULL,
  destinataire_id  BIGINT UNSIGNED NOT NULL,
  canal            VARCHAR(10)  NOT NULL,
  type_evenement   VARCHAR(60)  NOT NULL,
  titre            VARCHAR(255) NOT NULL,
  corps            TEXT         NULL,
  lien             VARCHAR(500) NULL,
  statut           VARCHAR(10)  NOT NULL DEFAULT 'A_ENVOYER',
  lu_le            DATETIME(6)  NULL,
  cree_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  KEY ix_notif_dest (destinataire_id, lu_le, cree_le),
  CONSTRAINT fk_notif_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_notif_user FOREIGN KEY (destinataire_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_notif_canal  CHECK (canal IN ('PLATEFORME','EMAIL','SMS','PUSH')),
  CONSTRAINT ck_notif_statut CHECK (statut IN ('A_ENVOYER','ENVOYEE','ECHEC'))
) ENGINE=InnoDB COMMENT='F-52 ; le contenu des notifications ne révèle jamais un sujet confidentiel';

-- ---------- Partage, publication, consultation --------------------------------

CREATE TABLE partage (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  document_id      BIGINT UNSIGNED NOT NULL,
  destinataire_id  BIGINT UNSIGNED NOT NULL COMMENT 'Collègue',
  droit            VARCHAR(12)  NOT NULL,
  expire_le        DATETIME(6)  NULL,
  partage_par_id   BIGINT UNSIGNED NOT NULL,
  cree_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_partage (document_id, destinataire_id),
  CONSTRAINT fk_pa_doc  FOREIGN KEY (etablissement_id, document_id) REFERENCES document (etablissement_id, id),
  CONSTRAINT fk_pa_dest FOREIGN KEY (destinataire_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_pa_par  FOREIGN KEY (partage_par_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_pa_droit CHECK (droit IN ('LECTURE','MODIFICATION'))
) ENGINE=InnoDB COMMENT='F-61';

CREATE TABLE publication (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  document_id      BIGINT UNSIGNED NOT NULL,
  version_id       BIGINT UNSIGNED NOT NULL COMMENT 'Version validée publiée',
  portee           VARCHAR(12)  NOT NULL DEFAULT 'CIBLE',
  cible_id         BIGINT UNSIGNED NULL,
  obligatoire      TINYINT(1)   NOT NULL DEFAULT 0 COMMENT 'Ressource obligatoire pour la cible : gratuite (RG-19)',
  date_publication DATETIME(6)  NOT NULL,
  statut           VARCHAR(10)  NOT NULL DEFAULT 'PROGRAMMEE',
  publie_par_id    BIGINT UNSIGNED NOT NULL,
  KEY ix_pub_echeance (statut, date_publication),
  KEY ix_pub_cible (etablissement_id, cible_id, statut),
  CONSTRAINT fk_pub_doc   FOREIGN KEY (etablissement_id, document_id) REFERENCES document (etablissement_id, id),
  CONSTRAINT fk_pub_ver   FOREIGN KEY (etablissement_id, version_id) REFERENCES version_document (etablissement_id, id),
  CONSTRAINT fk_pub_cible FOREIGN KEY (etablissement_id, cible_id) REFERENCES cible_pedagogique (etablissement_id, id),
  CONSTRAINT fk_pub_user  FOREIGN KEY (publie_par_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_pub_portee CHECK (portee IN ('CIBLE','ETABLISSEMENT','OUVERTE')),
  CONSTRAINT ck_pub_cible  CHECK (portee <> 'CIBLE' OR cible_id IS NOT NULL),
  CONSTRAINT ck_pub_statut CHECK (statut IN ('PROGRAMMEE','EFFECTIVE','RETIREE'))
) ENGINE=InnoDB COMMENT='F-60, F-62';

CREATE TABLE favori (
  utilisateur_id BIGINT UNSIGNED NOT NULL,
  document_id    BIGINT UNSIGNED NOT NULL,
  cree_le        DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (utilisateur_id, document_id),
  CONSTRAINT fk_fav_user FOREIGN KEY (utilisateur_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_fav_doc  FOREIGN KEY (document_id) REFERENCES document (id)
) ENGINE=InnoDB COMMENT='F-42 (C)';

CREATE TABLE consultation (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  document_id      BIGINT UNSIGNED NOT NULL,
  utilisateur_id   BIGINT UNSIGNED NOT NULL,
  type_acces       VARCHAR(15)  NOT NULL,
  cree_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  KEY ix_consult_doc (etablissement_id, document_id, cree_le),
  KEY ix_consult_user (utilisateur_id, cree_le),
  CONSTRAINT fk_cons_doc  FOREIGN KEY (document_id) REFERENCES document (id),
  CONSTRAINT fk_cons_user FOREIGN KEY (utilisateur_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_cons_type CHECK (type_acces IN ('APERCU','TELECHARGEMENT'))
) ENGINE=InnoDB COMMENT='Statistiques et historique de consultation';

CREATE TABLE signalement (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  document_id      BIGINT UNSIGNED NOT NULL,
  auteur_id        BIGINT UNSIGNED NOT NULL,
  motif            VARCHAR(30)  NOT NULL,
  description      TEXT         NULL,
  statut           VARCHAR(10)  NOT NULL DEFAULT 'OUVERT',
  traite_par_id    BIGINT UNSIGNED NULL,
  cree_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  CONSTRAINT fk_sig_doc  FOREIGN KEY (document_id) REFERENCES document (id),
  CONSTRAINT fk_sig_user FOREIGN KEY (auteur_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_sig_trt  FOREIGN KEY (traite_par_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_sig_motif  CHECK (motif IN ('DROIT_AUTEUR','ERREUR','INAPPROPRIE','AUTRE')),
  CONSTRAINT ck_sig_statut CHECK (statut IN ('OUVERT','TRAITE','REJETE'))
) ENGINE=InnoDB COMMENT='Signalement de contenus non conformes (CDC §8.5)';

CREATE TABLE acces_nominatif (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  document_id      BIGINT UNSIGNED NOT NULL,
  utilisateur_id   BIGINT UNSIGNED NOT NULL,
  motif            VARCHAR(12)  NOT NULL COMMENT 'AUTEUR, CO_AUTEUR, VALIDEUR',
  telechargement   TINYINT(1)   NOT NULL DEFAULT 0 COMMENT 'Téléchargement autorisé avant l''épreuve (F-71)',
  designe_par_id   BIGINT UNSIGNED NOT NULL,
  cree_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  revoque_le       DATETIME(6)  NULL,
  UNIQUE KEY uq_acces_nominatif (document_id, utilisateur_id),
  CONSTRAINT fk_an_doc  FOREIGN KEY (etablissement_id, document_id) REFERENCES document (etablissement_id, id),
  CONSTRAINT fk_an_user FOREIGN KEY (utilisateur_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_an_par  FOREIGN KEY (designe_par_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_an_motif CHECK (motif IN ('AUTEUR','CO_AUTEUR','VALIDEUR'))
) ENGINE=InnoDB COMMENT='Espace confidentiel : seules ces personnes accèdent au contenu (F-70, RG-03)';

CREATE TABLE cloture_annee (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  annee_id         BIGINT UNSIGNED NOT NULL,
  lancee_par_id    BIGINT UNSIGNED NOT NULL,
  statut           VARCHAR(10)  NOT NULL DEFAULT 'EN_COURS',
  nb_archives      INT UNSIGNED NOT NULL DEFAULT 0,
  debut_le         DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  fin_le           DATETIME(6)  NULL,
  UNIQUE KEY uq_cloture (etablissement_id, annee_id),
  CONSTRAINT fk_clo_annee FOREIGN KEY (etablissement_id, annee_id) REFERENCES annee_academique (etablissement_id, id),
  CONSTRAINT fk_clo_user  FOREIGN KEY (lancee_par_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_clo_statut CHECK (statut IN ('EN_COURS','TERMINEE','ECHEC'))
) ENGINE=InnoDB COMMENT='F-80 : remplace l''entité « Archive » (l''archivage est un statut, pas une copie)';
