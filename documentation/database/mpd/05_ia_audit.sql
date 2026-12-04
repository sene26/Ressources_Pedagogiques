-- =============================================================================
-- Fichier 05 : intelligence artificielle, audit, outbox
-- =============================================================================

CREATE TABLE fournisseur_ia (
  id                          BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  nom                         VARCHAR(100) NOT NULL,
  type_service                VARCHAR(12)  NOT NULL,
  hebergement                 VARCHAR(10)  NOT NULL,
  sans_entrainement_contractuel TINYINT(1) NOT NULL DEFAULT 0 COMMENT 'Engagement : pas d''entraînement sur nos données (RG-35)',
  actif                       TINYINT(1)   NOT NULL DEFAULT 0,
  UNIQUE KEY uq_fia_nom (nom),
  CONSTRAINT ck_fia_type CHECK (type_service IN ('LLM_API','LLM_LOCAL','OCR','HTR','SIMILITUDE','DETECTION_IA')),
  CONSTRAINT ck_fia_heb  CHECK (hebergement IN ('LOCAL','NATIONAL','ETRANGER'))
) ENGINE=InnoDB COMMENT='Les clés API sont dans le gestionnaire de secrets, pas en base';

CREATE TABLE modele_ia (
  id             BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  fournisseur_id BIGINT UNSIGNED NOT NULL,
  nom            VARCHAR(100) NOT NULL,
  version        VARCHAR(50)  NOT NULL,
  capacites      JSON         NULL,
  UNIQUE KEY uq_modele_ia (fournisseur_id, nom, version),
  CONSTRAINT fk_mia_fourn FOREIGN KEY (fournisseur_id) REFERENCES fournisseur_ia (id),
  CONSTRAINT ck_mia_json  CHECK (capacites IS NULL OR JSON_VALID(capacites))
) ENGINE=InnoDB;

CREATE TABLE autorisation_fournisseur_ia (
  etablissement_id       BIGINT UNSIGNED NOT NULL,
  fournisseur_id         BIGINT UNSIGNED NOT NULL,
  donnees_apprenants     TINYINT(1) NOT NULL DEFAULT 0 COMMENT 'Copies anonymisées autorisées',
  contenus_confidentiels TINYINT(1) NOT NULL DEFAULT 0 COMMENT 'Sujets non publiés : 0 par défaut',
  autorise_par_id        BIGINT UNSIGNED NOT NULL,
  autorise_le            DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (etablissement_id, fournisseur_id),
  CONSTRAINT fk_afi_etab  FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_afi_fourn FOREIGN KEY (fournisseur_id) REFERENCES fournisseur_ia (id),
  CONSTRAINT fk_afi_user  FOREIGN KEY (autorise_par_id) REFERENCES utilisateur (id)
) ENGINE=InnoDB COMMENT='Politique IA par établissement (PM §7.5)';

CREATE TABLE traitement_ia (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  uuid             UUID         NOT NULL,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  modele_id        BIGINT UNSIGNED NULL COMMENT 'NULL si aucun service configuré',
  type_traitement  VARCHAR(15)  NOT NULL,
  statut           VARCHAR(25)  NOT NULL DEFAULT 'EN_FILE',
  objet_type       VARCHAR(30)  NOT NULL COMMENT 'copie, document, session_correction...',
  objet_id         BIGINT UNSIGNED NOT NULL,
  entree_anonymisee TINYINT(1)  NOT NULL DEFAULT 0,
  demande_par_id   BIGINT UNSIGNED NOT NULL,
  erreur           TEXT         NULL,
  cout_estime      DECIMAL(10,4) NULL,
  cree_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  termine_le       DATETIME(6)  NULL,
  UNIQUE KEY uq_tia_uuid (uuid),
  UNIQUE KEY uq_tia_etab_id (etablissement_id, id),
  KEY ix_tia_objet (etablissement_id, objet_type, objet_id),
  CONSTRAINT fk_tia_etab   FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_tia_modele FOREIGN KEY (modele_id) REFERENCES modele_ia (id),
  CONSTRAINT fk_tia_user   FOREIGN KEY (demande_par_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_tia_type   CHECK (type_traitement IN ('CREATION','CORRECTION','TRANSCRIPTION','SIMILITUDE','DETECTION_IA','RETOUR','SYNTHESE','RECOMMANDATION')),
  CONSTRAINT ck_tia_statut CHECK (statut IN ('EN_FILE','EN_COURS','TERMINE','ECHEC','SERVICE_NON_CONFIGURE')),
  CONSTRAINT ck_tia_modele CHECK (statut IN ('SERVICE_NON_CONFIGURE','EN_FILE') OR modele_id IS NOT NULL)
) ENGINE=InnoDB COMMENT='Traçabilité de chaque appel (RP-11 : jamais de résultat fictif)';

CREATE TABLE proposition_ia (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  traitement_id    BIGINT UNSIGNED NOT NULL,
  nature           VARCHAR(15)  NOT NULL,
  critere_id       BIGINT UNSIGNED NULL COMMENT 'Question concernée (correction)',
  contenu          JSON         NOT NULL,
  limites          TEXT         NOT NULL COMMENT 'Limites affichées avec la proposition',
  statut           VARCHAR(10)  NOT NULL DEFAULT 'PROPOSEE',
  UNIQUE KEY uq_pia_etab_id (etablissement_id, id),
  CONSTRAINT fk_pia_tia  FOREIGN KEY (etablissement_id, traitement_id) REFERENCES traitement_ia (etablissement_id, id),
  CONSTRAINT fk_pia_crit FOREIGN KEY (critere_id) REFERENCES critere_evaluation (id),
  CONSTRAINT ck_pia_nature CHECK (nature IN ('NOTE','COMMENTAIRE','RETOUR','CONTENU','SYNTHESE','TRANSCRIPTION')),
  CONSTRAINT ck_pia_statut CHECK (statut IN ('PROPOSEE','ACCEPTEE','MODIFIEE','REJETEE')),
  CONSTRAINT ck_pia_json   CHECK (JSON_VALID(contenu))
) ENGINE=InnoDB COMMENT='Inclut « RetourPedagogique » (nature = RETOUR)';

CREATE TABLE validation_humaine (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  proposition_id   BIGINT UNSIGNED NOT NULL,
  decideur_id      BIGINT UNSIGNED NOT NULL,
  decision         VARCHAR(10)  NOT NULL,
  valeur_finale    JSON         NULL,
  decide_le        DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_vh_prop (proposition_id),
  CONSTRAINT fk_vh_prop FOREIGN KEY (etablissement_id, proposition_id) REFERENCES proposition_ia (etablissement_id, id),
  CONSTRAINT fk_vh_user FOREIGN KEY (decideur_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_vh_decision CHECK (decision IN ('ACCEPTEE','MODIFIEE','REJETEE')),
  CONSTRAINT ck_vh_valeur   CHECK (decision = 'REJETEE' OR (valeur_finale IS NOT NULL AND JSON_VALID(valeur_finale)))
) ENGINE=InnoDB COMMENT='RG-33 : trace de la décision humaine';

ALTER TABLE point_question
  ADD CONSTRAINT fk_pq_validation_humaine FOREIGN KEY (validation_humaine_id) REFERENCES validation_humaine (id);

CREATE TABLE rapport_similitude (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  traitement_id    BIGINT UNSIGNED NOT NULL,
  copie_id         BIGINT UNSIGNED NOT NULL,
  taux             DECIMAL(5,2) NULL,
  indice_generation_ia DECIMAL(5,2) NULL COMMENT 'Indice, jamais une preuve (F-113)',
  passages         JSON         NULL,
  sources          JSON         NULL,
  examine_par_id   BIGINT UNSIGNED NULL,
  observation_enseignant TEXT   NULL,
  explication_apprenant  TEXT   NULL COMMENT 'RG-34 : l''apprenant peut s''expliquer',
  CONSTRAINT fk_rs_tia   FOREIGN KEY (etablissement_id, traitement_id) REFERENCES traitement_ia (etablissement_id, id),
  CONSTRAINT fk_rs_copie FOREIGN KEY (etablissement_id, copie_id) REFERENCES copie (etablissement_id, id),
  CONSTRAINT fk_rs_user  FOREIGN KEY (examine_par_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_rs_taux  CHECK (taux IS NULL OR taux BETWEEN 0 AND 100),
  CONSTRAINT ck_rs_ind   CHECK (indice_generation_ia IS NULL OR indice_generation_ia BETWEEN 0 AND 100)
) ENGINE=InnoDB COMMENT='F-108, F-113 ; aucune colonne de sanction : aucune décision automatique';

-- ---------- Audit et traçabilité ------------------------------------------------

CREATE TABLE journal_audit (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NULL,
  acteur_id        BIGINT UNSIGNED NULL,
  action           VARCHAR(60)  NOT NULL COMMENT 'Ex. document.consulter, note.modifier, anonymat.lever',
  objet_type       VARCHAR(40)  NOT NULL,
  objet_id         BIGINT UNSIGNED NULL,
  resultat         VARCHAR(8)   NOT NULL DEFAULT 'SUCCES',
  ip               VARCHAR(45)  NULL,
  agent            VARCHAR(255) NULL,
  details          JSON         NULL,
  empreinte_precedente CHAR(64) NULL,
  empreinte        CHAR(64)     NOT NULL COMMENT 'SHA-256(ligne ∥ empreinte précédente) : chaînage',
  cree_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  KEY ix_audit_objet (etablissement_id, objet_type, objet_id, cree_le),
  KEY ix_audit_acteur (acteur_id, cree_le),
  CONSTRAINT ck_audit_resultat CHECK (resultat IN ('SUCCES','REFUS','ECHEC')),
  CONSTRAINT ck_audit_json CHECK (details IS NULL OR JSON_VALID(details))
) ENGINE=InnoDB COMMENT='Ajout seul (déclencheurs) ; pas de FK pour ne jamais bloquer l''écriture d''un journal';

CREATE TABLE journal_connexion (
  id             BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  utilisateur_id BIGINT UNSIGNED NULL,
  identifiant_saisi_hash CHAR(64) NULL COMMENT 'Haché si le compte n''existe pas',
  methode        VARCHAR(5)   NOT NULL,
  succes         TINYINT(1)   NOT NULL,
  ip             VARCHAR(45)  NULL,
  agent          VARCHAR(255) NULL,
  cree_le        DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  KEY ix_jc_user (utilisateur_id, cree_le),
  KEY ix_jc_ip (ip, cree_le),
  CONSTRAINT ck_jc_methode CHECK (methode IN ('MDP','SSO','2FA'))
) ENGINE=InnoDB;

CREATE TABLE evenement_securite (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NULL,
  utilisateur_id   BIGINT UNSIGNED NULL,
  type_evenement   VARCHAR(30)  NOT NULL,
  gravite          VARCHAR(8)   NOT NULL,
  details          JSON         NULL,
  traite           TINYINT(1)   NOT NULL DEFAULT 0,
  cree_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  KEY ix_es (etablissement_id, traite, gravite, cree_le),
  CONSTRAINT ck_es_type CHECK (type_evenement IN ('ACCES_REFUSE','ACCES_CONFIDENTIEL_REFUSE','FORCE_BRUTE','WEBHOOK_INVALIDE','FICHIER_INFECTE','TENANT_INCOHERENT','AUTRE')),
  CONSTRAINT ck_es_gravite CHECK (gravite IN ('INFO','ALERTE','CRITIQUE'))
) ENGINE=InnoDB COMMENT='RP-05';

CREATE TABLE historique_modification (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NULL,
  table_nom        VARCHAR(64)  NOT NULL,
  ligne_id         BIGINT UNSIGNED NOT NULL,
  acteur_id        BIGINT UNSIGNED NULL,
  avant            JSON         NULL,
  apres            JSON         NULL,
  cree_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  KEY ix_hm (table_nom, ligne_id, cree_le)
) ENGINE=InnoDB COMMENT='Historique des modifications sensibles (notes, tarifs, rôles)';

CREATE TABLE outbox_evenement (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NULL,
  type_evenement   VARCHAR(60)  NOT NULL,
  agregat_type     VARCHAR(40)  NOT NULL,
  agregat_id       BIGINT UNSIGNED NOT NULL,
  charge_utile     JSON         NOT NULL,
  tentatives       SMALLINT UNSIGNED NOT NULL DEFAULT 0,
  traite_le        DATETIME(6)  NULL,
  cree_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  KEY ix_outbox_a_traiter (traite_le, id),
  CONSTRAINT ck_outbox_json CHECK (JSON_VALID(charge_utile))
) ENGINE=InnoDB COMMENT='Outbox transactionnelle : synchronisation fiable vers OpenSearch et notifications';
