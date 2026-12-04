-- =============================================================================
-- Fichier 03 : évaluations, banques de questions, barèmes, correction des copies
-- =============================================================================

CREATE TABLE banque_question (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  proprietaire_id  BIGINT UNSIGNED NOT NULL,
  discipline_id    BIGINT UNSIGNED NOT NULL,
  nom              VARCHAR(255) NOT NULL,
  partagee         TINYINT(1)   NOT NULL DEFAULT 0,
  CONSTRAINT fk_bq_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_bq_user FOREIGN KEY (proprietaire_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_bq_disc FOREIGN KEY (discipline_id) REFERENCES discipline (id)
) ENGINE=InnoDB COMMENT='F-13';

CREATE TABLE question (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  banque_id        BIGINT UNSIGNED NOT NULL,
  chapitre_id      BIGINT UNSIGNED NULL,
  competence_id    BIGINT UNSIGNED NULL,
  type_question    VARCHAR(10)  NOT NULL,
  enonce           JSON         NOT NULL COMMENT 'Contenu riche (LaTeX, images)',
  reponses         JSON         NULL COMMENT 'Propositions et réponse(s) correcte(s)',
  difficulte       TINYINT UNSIGNED NOT NULL DEFAULT 2,
  points_defaut    DECIMAL(6,2) NOT NULL DEFAULT 1.00,
  KEY ix_question_tirage (banque_id, chapitre_id, difficulte),
  CONSTRAINT fk_q_banque FOREIGN KEY (banque_id) REFERENCES banque_question (id),
  CONSTRAINT fk_q_chap   FOREIGN KEY (chapitre_id) REFERENCES chapitre (id),
  CONSTRAINT fk_q_comp   FOREIGN KEY (competence_id) REFERENCES competence (id),
  CONSTRAINT ck_q_type   CHECK (type_question IN ('QCM','VRAI_FAUX','COURTE','PROBLEME')),
  CONSTRAINT ck_q_diff   CHECK (difficulte BETWEEN 1 AND 5),
  CONSTRAINT ck_q_points CHECK (points_defaut >= 0),
  CONSTRAINT ck_q_json   CHECK (JSON_VALID(enonce) AND (reponses IS NULL OR JSON_VALID(reponses)))
) ENGINE=InnoDB;

CREATE TABLE evaluation (
  id                  BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  uuid                UUID         NOT NULL,
  etablissement_id    BIGINT UNSIGNED NOT NULL,
  cible_id            BIGINT UNSIGNED NOT NULL COMMENT 'Classe, groupe, UE ou EC évalués',
  annee_id            BIGINT UNSIGNED NOT NULL,
  intitule            VARCHAR(255) NOT NULL,
  type_evaluation     VARCHAR(12)  NOT NULL,
  mode_notation       VARCHAR(12)  NOT NULL DEFAULT 'POINTS' COMMENT 'COMPETENCES au primaire (RG-31)',
  document_sujet_id   BIGINT UNSIGNED NULL,
  document_corrige_id BIGINT UNSIGNED NULL,
  date_epreuve        DATETIME(6)  NULL,
  duree_minutes       SMALLINT UNSIGNED NULL,
  graine_tirage       VARCHAR(64)  NULL COMMENT 'Sujet généré par tirage (reproductible)',
  responsable_id      BIGINT UNSIGNED NOT NULL,
  UNIQUE KEY uq_evaluation_uuid (uuid),
  UNIQUE KEY uq_evaluation_etab_id (etablissement_id, id),
  CONSTRAINT fk_ev_cible   FOREIGN KEY (etablissement_id, cible_id) REFERENCES cible_pedagogique (etablissement_id, id),
  CONSTRAINT fk_ev_annee   FOREIGN KEY (etablissement_id, annee_id) REFERENCES annee_academique (etablissement_id, id),
  CONSTRAINT fk_ev_sujet   FOREIGN KEY (etablissement_id, document_sujet_id) REFERENCES document (etablissement_id, id),
  CONSTRAINT fk_ev_corrige FOREIGN KEY (etablissement_id, document_corrige_id) REFERENCES document (etablissement_id, id),
  CONSTRAINT fk_ev_resp    FOREIGN KEY (responsable_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_ev_type CHECK (type_evaluation IN ('DEVOIR','COMPOSITION','EXAMEN_S1','EXAMEN_S2','EXAMEN_BLANC','QCM','PROJET','MEMOIRE')),
  CONSTRAINT ck_ev_mode CHECK (mode_notation IN ('POINTS','COMPETENCES'))
) ENGINE=InnoDB COMMENT='Remplace « SujetEvaluation » : le sujet est un document de type sensible';

CREATE TABLE evaluation_question (
  evaluation_id BIGINT UNSIGNED NOT NULL,
  question_id   BIGINT UNSIGNED NOT NULL,
  rang          SMALLINT UNSIGNED NOT NULL,
  PRIMARY KEY (evaluation_id, question_id),
  CONSTRAINT fk_eq_ev FOREIGN KEY (evaluation_id) REFERENCES evaluation (id),
  CONSTRAINT fk_eq_q  FOREIGN KEY (question_id) REFERENCES question (id)
) ENGINE=InnoDB;

CREATE TABLE bareme (
  id            BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  evaluation_id BIGINT UNSIGNED NOT NULL,
  total         DECIMAL(6,2) NOT NULL COMMENT 'Ex. 20.00',
  fige          TINYINT(1)   NOT NULL DEFAULT 0 COMMENT 'Figé à l''ouverture de la correction',
  UNIQUE KEY uq_bareme_eval (evaluation_id),
  CONSTRAINT ck_bareme_total CHECK (total > 0),
  CONSTRAINT fk_bareme_evaluation FOREIGN KEY (evaluation_id) REFERENCES evaluation (id)
) ENGINE=InnoDB;

CREATE TABLE critere_evaluation (
  id            BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  bareme_id     BIGINT UNSIGNED NOT NULL,
  parent_id     BIGINT UNSIGNED NULL COMMENT 'Question parente (sous-question)',
  code          VARCHAR(20)  NOT NULL COMMENT 'Ex. Q1, Q1.a',
  libelle       VARCHAR(500) NOT NULL,
  points_max    DECIMAL(6,2) NULL COMMENT 'NULL en notation par compétences',
  competence_id BIGINT UNSIGNED NULL,
  rang          SMALLINT UNSIGNED NOT NULL,
  UNIQUE KEY uq_critere (bareme_id, code),
  CONSTRAINT fk_crit_bar    FOREIGN KEY (bareme_id) REFERENCES bareme (id),
  CONSTRAINT fk_crit_parent FOREIGN KEY (parent_id) REFERENCES critere_evaluation (id),
  CONSTRAINT fk_crit_comp   FOREIGN KEY (competence_id) REFERENCES competence (id),
  CONSTRAINT ck_crit_points CHECK (points_max IS NULL OR points_max >= 0),
  CONSTRAINT ck_crit_mode   CHECK (points_max IS NOT NULL OR competence_id IS NOT NULL)
) ENGINE=InnoDB COMMENT='Questions et sous-questions du barème (F-100)';

CREATE TABLE session_correction (
  id                   BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  uuid                 UUID         NOT NULL,
  etablissement_id     BIGINT UNSIGNED NOT NULL,
  evaluation_id        BIGINT UNSIGNED NOT NULL,
  statut               VARCHAR(12)  NOT NULL DEFAULT 'PREPARATION',
  anonyme              TINYINT(1)   NOT NULL DEFAULT 1,
  double_correction    TINYINT(1)   NOT NULL DEFAULT 0,
  seuil_arbitrage      DECIMAL(6,2) NULL COMMENT 'Écart déclenchant l''arbitrage (F-106)',
  date_limite_depot    DATETIME(6)  NULL,
  accepte_retard       TINYINT(1)   NOT NULL DEFAULT 0,
  date_restitution     DATETIME(6)  NULL COMMENT 'F-109',
  restituee_le         DATETIME(6)  NULL,
  delai_revision_jours SMALLINT UNSIGNED NULL COMMENT 'F-110',
  deliberation_le      DATETIME(6)  NULL COMMENT 'Enregistrée manuellement ou reçue de la scolarité',
  president_jury_id    BIGINT UNSIGNED NULL,
  responsable_id       BIGINT UNSIGNED NOT NULL,
  cree_le              DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_session_uuid (uuid),
  UNIQUE KEY uq_session_etab_id (etablissement_id, id),
  CONSTRAINT fk_sc_ev   FOREIGN KEY (etablissement_id, evaluation_id) REFERENCES evaluation (etablissement_id, id),
  CONSTRAINT fk_sc_pj   FOREIGN KEY (president_jury_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_sc_resp FOREIGN KEY (responsable_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_sc_statut CHECK (statut IN ('PREPARATION','COLLECTE','CORRECTION','ARBITRAGE','DELIBERATION','RESTITUTION','REVISION','CLOSE','ARCHIVEE')),
  CONSTRAINT ck_sc_seuil  CHECK (double_correction = 0 OR seuil_arbitrage IS NOT NULL)
) ENGINE=InnoDB COMMENT='F-100 ; « Restitution » portée par les colonnes date_restitution / restituee_le';

CREATE TABLE lot_numerisation (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  session_id       BIGINT UNSIGNED NOT NULL,
  fichier_id       BIGINT UNSIGNED NOT NULL COMMENT 'PDF groupé numérisé',
  statut           VARCHAR(12)  NOT NULL DEFAULT 'A_DECOUPER',
  decoupage        JSON         NULL COMMENT 'Pages par copie détectées (codes QR)',
  verifie_par_id   BIGINT UNSIGNED NULL,
  CONSTRAINT fk_lot_sess FOREIGN KEY (etablissement_id, session_id) REFERENCES session_correction (etablissement_id, id),
  CONSTRAINT fk_lot_fic  FOREIGN KEY (etablissement_id, fichier_id) REFERENCES fichier (etablissement_id, id),
  CONSTRAINT fk_lot_user FOREIGN KEY (verifie_par_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_lot_statut CHECK (statut IN ('A_DECOUPER','A_VERIFIER','VALIDE','ECHEC')),
  CONSTRAINT ck_lot_json CHECK (decoupage IS NULL OR JSON_VALID(decoupage))
) ENGINE=InnoDB COMMENT='Numérisation groupée et découpage (F-101)';

CREATE TABLE copie (
  id                  BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  uuid                UUID         NOT NULL,
  etablissement_id    BIGINT UNSIGNED NOT NULL,
  session_id          BIGINT UNSIGNED NOT NULL,
  apprenant_id        BIGINT UNSIGNED NOT NULL COMMENT 'Jamais exposé au correcteur en session anonyme',
  statut              VARCHAR(14)  NOT NULL DEFAULT 'ATTENDUE',
  fichier_original_id BIGINT UNSIGNED NULL COMMENT 'Original immuable (RP-09)',
  fichier_annote_id   BIGINT UNSIGNED NULL COMMENT 'Copie annotée générée à la restitution',
  lot_id              BIGINT UNSIGNED NULL,
  depose_le           DATETIME(6)  NULL COMMENT 'Heure déclarée par le client (hors ligne)',
  recu_le             DATETIME(6)  NULL COMMENT 'Heure de réception serveur',
  en_retard           TINYINT(1)   NOT NULL DEFAULT 0,
  UNIQUE KEY uq_copie_uuid (uuid),
  UNIQUE KEY uq_copie (session_id, apprenant_id),
  UNIQUE KEY uq_copie_etab_id (etablissement_id, id),
  KEY ix_copie_statut (etablissement_id, session_id, statut),
  CONSTRAINT fk_copie_sess FOREIGN KEY (etablissement_id, session_id) REFERENCES session_correction (etablissement_id, id),
  CONSTRAINT fk_copie_app  FOREIGN KEY (apprenant_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_copie_orig FOREIGN KEY (etablissement_id, fichier_original_id) REFERENCES fichier (etablissement_id, id),
  CONSTRAINT fk_copie_ann  FOREIGN KEY (etablissement_id, fichier_annote_id) REFERENCES fichier (etablissement_id, id),
  CONSTRAINT fk_copie_lot  FOREIGN KEY (lot_id) REFERENCES lot_numerisation (id),
  CONSTRAINT ck_copie_statut CHECK (statut IN ('ATTENDUE','ABSENTE','DEPOSEE','ANONYMISEE','AFFECTEE','EN_CORRECTION','CORRIGEE','EN_ARBITRAGE','VERROUILLEE','RESTITUEE','EN_REVISION','ARCHIVEE')),
  CONSTRAINT ck_copie_fichiers CHECK (fichier_annote_id IS NULL OR fichier_annote_id <> fichier_original_id)
) ENGINE=InnoDB COMMENT='F-101';

CREATE TABLE anonymat (
  id                BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id  BIGINT UNSIGNED NOT NULL,
  copie_id          BIGINT UNSIGNED NOT NULL,
  session_id        BIGINT UNSIGNED NOT NULL,
  numero            VARCHAR(12)  NOT NULL COMMENT 'Aléatoire, non séquentiel',
  identite_chiffree VARBINARY(512) NOT NULL COMMENT 'Lien vers l''apprenant, chiffré',
  leve_le           DATETIME(6)  NULL,
  leve_par_id       BIGINT UNSIGNED NULL,
  UNIQUE KEY uq_anonymat_copie (copie_id),
  UNIQUE KEY uq_anonymat_numero (session_id, numero),
  CONSTRAINT fk_ano_copie FOREIGN KEY (etablissement_id, copie_id) REFERENCES copie (etablissement_id, id),
  CONSTRAINT fk_ano_sess  FOREIGN KEY (etablissement_id, session_id) REFERENCES session_correction (etablissement_id, id),
  CONSTRAINT fk_ano_user  FOREIGN KEY (leve_par_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_ano_levee CHECK ((leve_le IS NULL) = (leve_par_id IS NULL))
) ENGINE=InnoDB COMMENT='F-102 ; lecture réservée au service d''anonymat';

-- Fusion d'« AffectationCorrecteur » et « Correction » : une ligne = un correcteur
-- sur une copie, de l'affectation à la fin de sa correction (relation 1-1 évitée).
CREATE TABLE correction (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  copie_id         BIGINT UNSIGNED NOT NULL,
  correcteur_id    BIGINT UNSIGNED NOT NULL,
  rang             TINYINT UNSIGNED NOT NULL DEFAULT 1 COMMENT '1 = première correction, 2 = double correction',
  role_correction  VARCHAR(10)  NOT NULL DEFAULT 'CORRECTEUR',
  statut           VARCHAR(10)  NOT NULL DEFAULT 'AFFECTEE',
  total            DECIMAL(6,2) NULL,
  commentaire_general TEXT      NULL,
  affectee_le      DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  terminee_le      DATETIME(6)  NULL,
  UNIQUE KEY uq_correction (copie_id, rang, role_correction),
  UNIQUE KEY uq_correction_etab_id (etablissement_id, id),
  KEY ix_correction_correcteur (correcteur_id, statut),
  CONSTRAINT fk_cor_copie FOREIGN KEY (etablissement_id, copie_id) REFERENCES copie (etablissement_id, id),
  CONSTRAINT fk_cor_user  FOREIGN KEY (correcteur_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_cor_rang   CHECK (rang IN (1,2)),
  CONSTRAINT ck_cor_role   CHECK (role_correction IN ('CORRECTEUR','ARBITRE')),
  CONSTRAINT ck_cor_statut CHECK (statut IN ('AFFECTEE','EN_COURS','TERMINEE'))
) ENGINE=InnoDB COMMENT='Affectation et travail d''un correcteur (RG-29)';

CREATE TABLE annotation (
  id            BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  correction_id BIGINT UNSIGNED NOT NULL,
  page          SMALLINT UNSIGNED NOT NULL,
  type_annotation VARCHAR(12)  NOT NULL,
  geometrie     JSON         NOT NULL COMMENT 'Coordonnées normalisées, tracés du stylet',
  texte         TEXT         NULL,
  symbole       VARCHAR(20)  NULL,
  critere_id    BIGINT UNSIGNED NULL COMMENT 'Question concernée',
  cree_le       DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  KEY ix_annot (correction_id, page),
  CONSTRAINT fk_annot_cor  FOREIGN KEY (correction_id) REFERENCES correction (id),
  CONSTRAINT fk_annot_crit FOREIGN KEY (critere_id) REFERENCES critere_evaluation (id),
  CONSTRAINT ck_annot_type CHECK (type_annotation IN ('SURLIGNAGE','COMMENTAIRE','SYMBOLE','TRACE')),
  CONSTRAINT ck_annot_json CHECK (JSON_VALID(geometrie))
) ENGINE=InnoDB COMMENT='Calque séparé de l''original (F-103, RP-09)';

CREATE TABLE commentaire_type (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  proprietaire_id  BIGINT UNSIGNED NOT NULL,
  session_id       BIGINT UNSIGNED NULL COMMENT 'NULL = bibliothèque personnelle',
  texte            VARCHAR(500) NOT NULL,
  CONSTRAINT fk_ct_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_ct_user FOREIGN KEY (proprietaire_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_ct_sess FOREIGN KEY (session_id) REFERENCES session_correction (id)
) ENGINE=InnoDB COMMENT='Commentaires types réutilisables (F-103)';

CREATE TABLE point_question (
  id                     BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id       BIGINT UNSIGNED NOT NULL,
  correction_id          BIGINT UNSIGNED NOT NULL,
  critere_id             BIGINT UNSIGNED NOT NULL,
  points                 DECIMAL(6,2) NULL,
  maitrise               VARCHAR(10)  NULL COMMENT 'Primaire : ACQUIS, EN_COURS, NON_ACQUIS',
  origine                VARCHAR(10)  NOT NULL DEFAULT 'MANUELLE',
  validation_humaine_id  BIGINT UNSIGNED NULL COMMENT 'Obligatoire si origine = IA_VALIDEE (RG-33)',
  modifie_le             DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_point (correction_id, critere_id),
  CONSTRAINT fk_pq_cor  FOREIGN KEY (etablissement_id, correction_id) REFERENCES correction (etablissement_id, id),
  CONSTRAINT fk_pq_crit FOREIGN KEY (critere_id) REFERENCES critere_evaluation (id),
  CONSTRAINT ck_pq_valeur   CHECK (points IS NOT NULL OR maitrise IS NOT NULL),
  CONSTRAINT ck_pq_positif  CHECK (points IS NULL OR points >= 0),
  CONSTRAINT ck_pq_maitrise CHECK (maitrise IS NULL OR maitrise IN ('ACQUIS','EN_COURS','NON_ACQUIS')),
  CONSTRAINT ck_pq_origine  CHECK (origine IN ('MANUELLE','AUTO_QCM','IA_VALIDEE')),
  CONSTRAINT ck_pq_ia       CHECK (origine <> 'IA_VALIDEE' OR validation_humaine_id IS NOT NULL)
) ENGINE=InnoDB COMMENT='F-104 ; plafond du barème garanti par déclencheur (RP-08)';

CREATE TABLE note (
  id                BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id  BIGINT UNSIGNED NOT NULL,
  copie_id          BIGINT UNSIGNED NOT NULL,
  valeur            DECIMAL(6,2) NULL COMMENT 'NULL en notation par compétences',
  source            VARCHAR(12)  NOT NULL DEFAULT 'CORRECTION_1',
  verrouillee       TINYINT(1)   NOT NULL DEFAULT 0,
  verrouillee_le    DATETIME(6)  NULL,
  autorisation_courante_id BIGINT UNSIGNED NULL COMMENT 'Autorisation formelle en cours (RG-30)',
  modifie_le        DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_note_copie (copie_id),
  UNIQUE KEY uq_note_etab_id (etablissement_id, id),
  CONSTRAINT fk_note_copie FOREIGN KEY (etablissement_id, copie_id) REFERENCES copie (etablissement_id, id),
  CONSTRAINT ck_note_source CHECK (source IN ('CORRECTION_1','MOYENNE','ARBITRAGE','REVISION')),
  CONSTRAINT ck_note_positif CHECK (valeur IS NULL OR valeur >= 0),
  CONSTRAINT ck_note_verrou CHECK (verrouillee = 0 OR verrouillee_le IS NOT NULL)
) ENGINE=InnoDB COMMENT='Note retenue d''une copie';

CREATE TABLE autorisation_modification_note (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  note_id          BIGINT UNSIGNED NOT NULL,
  demandee_par_id  BIGINT UNSIGNED NOT NULL,
  accordee_par_id  BIGINT UNSIGNED NULL COMMENT 'Président du jury ou chef d''établissement',
  motif            TEXT         NOT NULL,
  statut           VARCHAR(10)  NOT NULL DEFAULT 'DEMANDEE',
  ancienne_valeur  DECIMAL(6,2) NULL,
  nouvelle_valeur  DECIMAL(6,2) NULL,
  cree_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  decide_le        DATETIME(6)  NULL,
  CONSTRAINT fk_amn_note FOREIGN KEY (etablissement_id, note_id) REFERENCES note (etablissement_id, id),
  CONSTRAINT fk_amn_dem  FOREIGN KEY (demandee_par_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_amn_acc  FOREIGN KEY (accordee_par_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_amn_statut CHECK (statut IN ('DEMANDEE','ACCORDEE','REFUSEE','UTILISEE')),
  CONSTRAINT ck_amn_tiers  CHECK (accordee_par_id IS NULL OR accordee_par_id <> demandee_par_id)
) ENGINE=InnoDB COMMENT='Déverrouillage formel d''une note (RG-30)';

ALTER TABLE note
  ADD CONSTRAINT fk_note_autorisation FOREIGN KEY (autorisation_courante_id) REFERENCES autorisation_modification_note (id);

CREATE TABLE arbitrage (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  copie_id         BIGINT UNSIGNED NOT NULL,
  ecart            DECIMAL(6,2) NOT NULL,
  arbitre_id       BIGINT UNSIGNED NULL,
  decision         DECIMAL(6,2) NULL,
  motif            TEXT         NULL,
  decide_le        DATETIME(6)  NULL,
  UNIQUE KEY uq_arbitrage_copie (copie_id),
  CONSTRAINT fk_arb_copie FOREIGN KEY (etablissement_id, copie_id) REFERENCES copie (etablissement_id, id),
  CONSTRAINT fk_arb_user  FOREIGN KEY (arbitre_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_arb_ecart CHECK (ecart >= 0)
) ENGINE=InnoDB COMMENT='F-106';

CREATE TABLE demande_revision (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  note_id          BIGINT UNSIGNED NOT NULL,
  apprenant_id     BIGINT UNSIGNED NOT NULL,
  motif            TEXT         NOT NULL,
  statut           VARCHAR(10)  NOT NULL DEFAULT 'OUVERTE',
  reponse          TEXT         NULL,
  traitee_par_id   BIGINT UNSIGNED NULL,
  cree_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  traitee_le       DATETIME(6)  NULL,
  CONSTRAINT fk_dr_note FOREIGN KEY (etablissement_id, note_id) REFERENCES note (etablissement_id, id),
  CONSTRAINT fk_dr_app  FOREIGN KEY (apprenant_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_dr_trt  FOREIGN KEY (traitee_par_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_dr_statut CHECK (statut IN ('OUVERTE','ACCEPTEE','REFUSEE')),
  CONSTRAINT ck_dr_reponse CHECK (statut = 'OUVERTE' OR (reponse IS NOT NULL AND traitee_par_id IS NOT NULL))
) ENGINE=InnoDB COMMENT='F-110';
