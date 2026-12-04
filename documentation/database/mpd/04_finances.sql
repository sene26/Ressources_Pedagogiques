-- =============================================================================
-- Fichier 04 : catalogue, tarification, commandes, paiements, téléchargements
-- Priorité CDC : S (F-90 à F-92, F-95 à F-97, F-99) ; C (F-93, F-94, F-98) —
-- les tables des fonctions C (abonnement, code_promotionnel, repartition_revenu)
-- seront créées en V2 et sont seulement décrites dans le dictionnaire.
-- =============================================================================

CREATE TABLE entree_catalogue (
  id                 BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id   BIGINT UNSIGNED NOT NULL,
  document_id        BIGINT UNSIGNED NOT NULL,
  visible            TINYINT(1)   NOT NULL DEFAULT 0,
  pages_apercu       TINYINT UNSIGNED NOT NULL DEFAULT 2 COMMENT 'Aperçu gratuit des premières pages (F-91)',
  consentement_auteur_id BIGINT UNSIGNED NULL COMMENT 'auteur_document ayant consenti (RG-21)',
  cree_le            DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_catalogue_doc (document_id),
  UNIQUE KEY uq_catalogue_etab_id (etablissement_id, id),
  CONSTRAINT fk_cat_doc  FOREIGN KEY (etablissement_id, document_id) REFERENCES document (etablissement_id, id),
  CONSTRAINT fk_cat_cons FOREIGN KEY (consentement_auteur_id) REFERENCES auteur_document (id),
  CONSTRAINT ck_cat_visible CHECK (visible = 0 OR consentement_auteur_id IS NOT NULL)
) ENGINE=InnoDB COMMENT='Remplace « Catalogue » : une entrée par document commercialisable';

CREATE TABLE tarif (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  entree_id        BIGINT UNSIGNED NOT NULL,
  mode_acces       VARCHAR(12)  NOT NULL,
  montant          DECIMAL(14,2) NOT NULL DEFAULT 0,
  devise           CHAR(3)      NOT NULL DEFAULT 'XOF',
  debut            DATETIME(6)  NOT NULL,
  fin              DATETIME(6)  NULL,
  fixe_par_id      BIGINT UNSIGNED NOT NULL COMMENT 'AE ou gestionnaire financier (RG-20)',
  KEY ix_tarif_actif (entree_id, debut, fin),
  CONSTRAINT fk_tarif_entree FOREIGN KEY (etablissement_id, entree_id) REFERENCES entree_catalogue (etablissement_id, id),
  CONSTRAINT fk_tarif_user   FOREIGN KEY (fixe_par_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_tarif_mode    CHECK (mode_acces IN ('GRATUIT','UNITE','ABONNEMENT','PACK')),
  CONSTRAINT ck_tarif_montant CHECK (montant >= 0 AND (mode_acces <> 'GRATUIT' OR montant = 0)),
  CONSTRAINT ck_tarif_dates   CHECK (fin IS NULL OR fin > debut)
) ENGINE=InnoDB COMMENT='F-90, F-91 ; historisé (jamais modifié, on clôture et on recrée)';

CREATE TABLE pack (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  nom              VARCHAR(255) NOT NULL,
  montant          DECIMAL(14,2) NOT NULL,
  devise           CHAR(3)      NOT NULL DEFAULT 'XOF',
  actif            TINYINT(1)   NOT NULL DEFAULT 1,
  UNIQUE KEY uq_pack_etab_id (etablissement_id, id),
  CONSTRAINT fk_pack_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT ck_pack_montant CHECK (montant >= 0)
) ENGINE=InnoDB;

CREATE TABLE pack_entree (
  pack_id   BIGINT UNSIGNED NOT NULL,
  entree_id BIGINT UNSIGNED NOT NULL,
  PRIMARY KEY (pack_id, entree_id),
  CONSTRAINT fk_pe_pack   FOREIGN KEY (pack_id) REFERENCES pack (id),
  CONSTRAINT fk_pe_entree FOREIGN KEY (entree_id) REFERENCES entree_catalogue (id)
) ENGINE=InnoDB;

CREATE TABLE fournisseur_paiement (
  id             BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  code           VARCHAR(20)  NOT NULL COMMENT 'PAYDUNYA, PAYTECH, CINETPAY, SANDBOX',
  environnement  VARCHAR(12)  NOT NULL,
  actif          TINYINT(1)   NOT NULL DEFAULT 0,
  UNIQUE KEY uq_fournisseur (code, environnement),
  CONSTRAINT ck_fp_env CHECK (environnement IN ('SANDBOX','PRODUCTION')),
  CONSTRAINT ck_fp_sandbox CHECK (code <> 'SANDBOX' OR environnement = 'SANDBOX')
) ENGINE=InnoDB COMMENT='Les secrets ne sont PAS en base : gestionnaire de secrets';

CREATE TABLE moyen_paiement (
  id             BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  fournisseur_id BIGINT UNSIGNED NOT NULL,
  code           VARCHAR(20)  NOT NULL,
  actif          TINYINT(1)   NOT NULL DEFAULT 1,
  UNIQUE KEY uq_moyen (fournisseur_id, code),
  CONSTRAINT fk_mp_fourn FOREIGN KEY (fournisseur_id) REFERENCES fournisseur_paiement (id),
  CONSTRAINT ck_mp_code CHECK (code IN ('WAVE','ORANGE_MONEY','FREE_MONEY','CARTE'))
) ENGINE=InnoDB COMMENT='Moyens réellement offerts par chaque agrégateur (F-92)';

CREATE TABLE commande (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  uuid             UUID         NOT NULL,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  acheteur_id      BIGINT UNSIGNED NOT NULL,
  beneficiaire_id  BIGINT UNSIGNED NULL COMMENT 'Enfant, si achat par un parent',
  reference        VARCHAR(30)  NOT NULL,
  statut           VARCHAR(20)  NOT NULL DEFAULT 'PANIER',
  montant_total    DECIMAL(14,2) NOT NULL DEFAULT 0,
  devise           CHAR(3)      NOT NULL DEFAULT 'XOF',
  cle_idempotence  VARCHAR(64)  NOT NULL,
  cree_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_commande_uuid (uuid),
  UNIQUE KEY uq_commande_ref (etablissement_id, reference),
  UNIQUE KEY uq_commande_idem (acheteur_id, cle_idempotence),
  UNIQUE KEY uq_commande_etab_id (etablissement_id, id),
  CONSTRAINT fk_cmd_etab FOREIGN KEY (etablissement_id) REFERENCES etablissement (id),
  CONSTRAINT fk_cmd_ach  FOREIGN KEY (acheteur_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_cmd_ben  FOREIGN KEY (beneficiaire_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_cmd_statut  CHECK (statut IN ('PANIER','EN_ATTENTE_PAIEMENT','PAYEE','ANNULEE','REMBOURSEE')),
  CONSTRAINT ck_cmd_montant CHECK (montant_total >= 0)
) ENGINE=InnoDB;

CREATE TABLE ligne_commande (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  commande_id      BIGINT UNSIGNED NOT NULL,
  entree_id        BIGINT UNSIGNED NULL,
  pack_id          BIGINT UNSIGNED NULL,
  tarif_id         BIGINT UNSIGNED NULL COMMENT 'Tarif appliqué (traçabilité du prix)',
  prix_unitaire    DECIMAL(14,2) NOT NULL COMMENT 'Prix figé à la validation',
  quantite         SMALLINT UNSIGNED NOT NULL DEFAULT 1,
  UNIQUE KEY uq_ligne_etab_id (etablissement_id, id),
  CONSTRAINT fk_lc_cmd    FOREIGN KEY (etablissement_id, commande_id) REFERENCES commande (etablissement_id, id),
  CONSTRAINT fk_lc_entree FOREIGN KEY (etablissement_id, entree_id) REFERENCES entree_catalogue (etablissement_id, id),
  CONSTRAINT fk_lc_pack   FOREIGN KEY (etablissement_id, pack_id) REFERENCES pack (etablissement_id, id),
  CONSTRAINT fk_lc_tarif  FOREIGN KEY (tarif_id) REFERENCES tarif (id),
  CONSTRAINT ck_lc_objet  CHECK ((entree_id IS NULL) <> (pack_id IS NULL)),
  CONSTRAINT ck_lc_prix   CHECK (prix_unitaire >= 0 AND quantite >= 1)
) ENGINE=InnoDB;

CREATE TABLE transaction_paiement (
  id                BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  uuid              UUID         NOT NULL,
  etablissement_id  BIGINT UNSIGNED NOT NULL,
  commande_id       BIGINT UNSIGNED NOT NULL,
  fournisseur_id    BIGINT UNSIGNED NOT NULL,
  moyen_id          BIGINT UNSIGNED NULL,
  reference_externe VARCHAR(100) NULL COMMENT 'Référence de l''agrégateur',
  montant           DECIMAL(14,2) NOT NULL,
  devise            CHAR(3)      NOT NULL,
  statut            VARCHAR(25)  NOT NULL DEFAULT 'INITIEE',
  cle_idempotence   VARCHAR(64)  NOT NULL,
  initiee_le        DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  confirmee_le      DATETIME(6)  NULL,
  UNIQUE KEY uq_tx_uuid (uuid),
  UNIQUE KEY uq_tx_externe (fournisseur_id, reference_externe),
  UNIQUE KEY uq_tx_idem (cle_idempotence),
  KEY ix_tx_statut (etablissement_id, statut, initiee_le),
  CONSTRAINT fk_tx_cmd   FOREIGN KEY (etablissement_id, commande_id) REFERENCES commande (etablissement_id, id),
  CONSTRAINT fk_tx_fourn FOREIGN KEY (fournisseur_id) REFERENCES fournisseur_paiement (id),
  CONSTRAINT fk_tx_moyen FOREIGN KEY (moyen_id) REFERENCES moyen_paiement (id),
  CONSTRAINT ck_tx_statut CHECK (statut IN ('INITIEE','EN_ATTENTE','CONFIRMEE','ECHOUEE','ANOMALIE','REMBOURSEE_PARTIELLEMENT','REMBOURSEE')),
  CONSTRAINT ck_tx_montant CHECK (montant > 0),
  CONSTRAINT ck_tx_confirmee CHECK (statut NOT IN ('CONFIRMEE','REMBOURSEE_PARTIELLEMENT','REMBOURSEE') OR (confirmee_le IS NOT NULL AND reference_externe IS NOT NULL))
) ENGINE=InnoDB COMMENT='Journal de toutes les transactions (RG-26) ; aucune donnée de carte (RG-25)';

CREATE TABLE confirmation_paiement (
  id                 BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  transaction_id     BIGINT UNSIGNED NULL COMMENT 'NULL si la référence est inconnue',
  fournisseur_id     BIGINT UNSIGNED NOT NULL,
  empreinte_charge   CHAR(64)     NOT NULL COMMENT 'SHA-256 de la notification brute',
  signature_valide   TINYINT(1)   NOT NULL,
  verifiee_serveur   TINYINT(1)   NOT NULL DEFAULT 0 COMMENT 'Statut revérifié par appel serveur à serveur',
  statut_annonce     VARCHAR(30)  NULL,
  recue_le           DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_confirmation (fournisseur_id, empreinte_charge),
  CONSTRAINT fk_conf_tx    FOREIGN KEY (transaction_id) REFERENCES transaction_paiement (id),
  CONSTRAINT fk_conf_fourn FOREIGN KEY (fournisseur_id) REFERENCES fournisseur_paiement (id)
) ENGINE=InnoDB COMMENT='Notifications reçues : l''unicité garantit l''idempotence (RP-06)';

CREATE TABLE recu (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  commande_id      BIGINT UNSIGNED NOT NULL,
  numero           VARCHAR(30)  NOT NULL COMMENT 'Séquence sans trou par établissement et par année',
  fichier_id       BIGINT UNSIGNED NULL,
  emis_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_recu_numero (etablissement_id, numero),
  UNIQUE KEY uq_recu_commande (commande_id),
  CONSTRAINT fk_recu_cmd FOREIGN KEY (etablissement_id, commande_id) REFERENCES commande (etablissement_id, id),
  CONSTRAINT fk_recu_fic FOREIGN KEY (fichier_id) REFERENCES fichier (id)
) ENGINE=InnoDB COMMENT='F-96';

CREATE TABLE remboursement (
  id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id BIGINT UNSIGNED NOT NULL,
  transaction_id   BIGINT UNSIGNED NOT NULL,
  motif            VARCHAR(15)  NOT NULL,
  description      TEXT         NULL,
  montant          DECIMAL(14,2) NOT NULL,
  statut           VARCHAR(10)  NOT NULL DEFAULT 'DEMANDE',
  demande_par_id   BIGINT UNSIGNED NOT NULL,
  valide_par_id    BIGINT UNSIGNED NULL,
  reference_externe VARCHAR(100) NULL,
  cree_le          DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  execute_le       DATETIME(6)  NULL,
  CONSTRAINT fk_remb_tx  FOREIGN KEY (transaction_id) REFERENCES transaction_paiement (id),
  CONSTRAINT fk_remb_dem FOREIGN KEY (demande_par_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_remb_val FOREIGN KEY (valide_par_id) REFERENCES utilisateur (id),
  CONSTRAINT ck_remb_motif   CHECK (motif IN ('DEFECTUEUX','DOUBLE_DEBIT','AUTRE')),
  CONSTRAINT ck_remb_statut  CHECK (statut IN ('DEMANDE','VALIDE','EXECUTE','REFUSE')),
  CONSTRAINT ck_remb_montant CHECK (montant > 0),
  CONSTRAINT ck_remb_valide  CHECK (statut IN ('DEMANDE','REFUSE') OR valide_par_id IS NOT NULL)
) ENGINE=InnoDB COMMENT='Procédure traçable (RG-24) ; montant cumulé ≤ montant payé vérifié par le service';

CREATE TABLE droit_telechargement (
  id                  BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  etablissement_id    BIGINT UNSIGNED NOT NULL,
  ligne_commande_id   BIGINT UNSIGNED NOT NULL,
  transaction_id      BIGINT UNSIGNED NOT NULL COMMENT 'Transaction CONFIRMEE (contrôlée par déclencheur)',
  beneficiaire_id     BIGINT UNSIGNED NOT NULL,
  document_id         BIGINT UNSIGNED NOT NULL,
  jeton_hash          CHAR(64)     NOT NULL COMMENT 'Seul le haché du jeton est stocké',
  max_telechargements SMALLINT UNSIGNED NOT NULL,
  nb_telechargements  SMALLINT UNSIGNED NOT NULL DEFAULT 0,
  expire_le           DATETIME(6)  NOT NULL,
  revoque             TINYINT(1)   NOT NULL DEFAULT 0 COMMENT 'Révoqué après remboursement',
  UNIQUE KEY uq_droit_jeton (jeton_hash),
  KEY ix_droit_benef (beneficiaire_id, document_id),
  CONSTRAINT fk_dt_ligne FOREIGN KEY (etablissement_id, ligne_commande_id) REFERENCES ligne_commande (etablissement_id, id),
  CONSTRAINT fk_dt_tx    FOREIGN KEY (transaction_id) REFERENCES transaction_paiement (id),
  CONSTRAINT fk_dt_user  FOREIGN KEY (beneficiaire_id) REFERENCES utilisateur (id),
  CONSTRAINT fk_dt_doc   FOREIGN KEY (etablissement_id, document_id) REFERENCES document (etablissement_id, id),
  CONSTRAINT ck_dt_compteur CHECK (nb_telechargements <= max_telechargements AND max_telechargements >= 1)
) ENGINE=InnoDB COMMENT='F-95 : créé uniquement après confirmation';

CREATE TABLE historique_telechargement (
  id         BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  droit_id   BIGINT UNSIGNED NOT NULL,
  fichier_filigrane_sha256 CHAR(64) NULL COMMENT 'Empreinte du PDF filigrané remis (F-97)',
  ip         VARCHAR(45)  NULL,
  cree_le    DATETIME(6)  NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  CONSTRAINT fk_ht_droit FOREIGN KEY (droit_id) REFERENCES droit_telechargement (id)
) ENGINE=InnoDB;
