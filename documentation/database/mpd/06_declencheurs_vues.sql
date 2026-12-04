-- =============================================================================
-- Fichier 06 : déclencheurs (invariants non exprimables en CHECK) et vues
-- Ces objets seront créés par des migrations Django RunSQL réversibles.
-- Les messages d'erreur sont relayés par le service en erreur métier 409/422.
-- =============================================================================

DELIMITER $$

-- RG-08 : une version figée est immuable ----------------------------------------
CREATE TRIGGER trg_version_immuable
BEFORE UPDATE ON version_document
FOR EACH ROW
BEGIN
  IF OLD.figee = 1 AND (
       NOT (NEW.contenu <=> OLD.contenu)
    OR NOT (NEW.empreinte_sha256 <=> OLD.empreinte_sha256)
    OR NEW.figee <> OLD.figee
    OR NEW.document_id <> OLD.document_id) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'RG-08 : version figée non modifiable';
  END IF;
END$$

CREATE TRIGGER trg_version_non_supprimable
BEFORE DELETE ON version_document
FOR EACH ROW
BEGIN
  IF OLD.figee = 1 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'RG-15 : l''historique des versions est conservé';
  END IF;
END$$

-- RG-13 : un document archivé est en lecture seule ----------------------------------
CREATE TRIGGER trg_document_archive_lecture_seule
BEFORE UPDATE ON document
FOR EACH ROW
BEGIN
  IF OLD.statut = 'ARCHIVE' AND (
       NEW.statut <> OLD.statut
    OR NEW.titre <> OLD.titre
    OR NOT (NEW.version_courante_id <=> OLD.version_courante_id)) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'RG-13 : document archivé en lecture seule';
  END IF;
END$$

-- RG-14 : aucune publication effective d'une version non validée ------------------
CREATE TRIGGER trg_publication_version_validee
BEFORE INSERT ON publication
FOR EACH ROW
BEGIN
  DECLARE v_valide INT DEFAULT 0;
  SELECT COUNT(*) INTO v_valide
    FROM validation v
   WHERE v.version_id = NEW.version_id
     AND v.decision = 'VALIDE';
  IF v_valide = 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'RG-14 : publication interdite sans validation pédagogique';
  END IF;
END$$

-- RG-22 : un sujet sensible non encore passé ne peut pas recevoir de tarif payant --
CREATE TRIGGER trg_tarif_document_vendable
BEFORE INSERT ON tarif
FOR EACH ROW
BEGIN
  DECLARE v_sensible TINYINT DEFAULT 0;
  DECLARE v_statut VARCHAR(12);
  DECLARE v_conf VARCHAR(12);
  DECLARE v_epreuve DATETIME(6);
  IF NEW.mode_acces <> 'GRATUIT' THEN
    SELECT t.sensible, d.statut, d.confidentialite, d.date_epreuve
      INTO v_sensible, v_statut, v_conf, v_epreuve
      FROM entree_catalogue e
      JOIN document d       ON d.id = e.document_id
      JOIN type_document t  ON t.id = d.type_document_id
     WHERE e.id = NEW.entree_id;
    IF v_conf = 'CONFIDENTIEL'
       OR (v_sensible = 1 AND (v_statut <> 'PUBLIE' OR v_epreuve IS NULL OR v_epreuve > UTC_TIMESTAMP(6))) THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'RG-22 : sujet non passé ou corrigé confidentiel non commercialisable';
    END IF;
  END IF;
END$$

-- RG-23 : un droit de téléchargement exige une transaction confirmée --------------
CREATE TRIGGER trg_droit_transaction_confirmee
BEFORE INSERT ON droit_telechargement
FOR EACH ROW
BEGIN
  DECLARE v_statut VARCHAR(25);
  SELECT statut INTO v_statut FROM transaction_paiement WHERE id = NEW.transaction_id;
  IF v_statut IS NULL OR v_statut <> 'CONFIRMEE' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'RG-23 : aucun accès avant confirmation du paiement';
  END IF;
END$$

-- RP-08 : les points ne dépassent jamais le maximum du barème ---------------------
CREATE TRIGGER trg_points_bareme_ins
BEFORE INSERT ON point_question
FOR EACH ROW
BEGIN
  DECLARE v_max DECIMAL(6,2);
  DECLARE v_verrou INT DEFAULT 0;
  SELECT points_max INTO v_max FROM critere_evaluation WHERE id = NEW.critere_id;
  IF NEW.points IS NOT NULL AND (v_max IS NULL OR NEW.points > v_max) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'RP-08 : points supérieurs au maximum du barème';
  END IF;
  SELECT COUNT(*) INTO v_verrou
    FROM correction c
    JOIN note n ON n.copie_id = c.copie_id
    LEFT JOIN autorisation_modification_note a ON a.id = n.autorisation_courante_id
   WHERE c.id = NEW.correction_id
     AND n.verrouillee = 1
     AND (a.statut IS NULL OR a.statut <> 'ACCORDEE');
  IF v_verrou > 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'RG-30 : note verrouillée';
  END IF;
END$$

CREATE TRIGGER trg_points_bareme_upd
BEFORE UPDATE ON point_question
FOR EACH ROW
BEGIN
  DECLARE v_max DECIMAL(6,2);
  DECLARE v_verrou INT DEFAULT 0;
  SELECT points_max INTO v_max FROM critere_evaluation WHERE id = NEW.critere_id;
  IF NEW.points IS NOT NULL AND (v_max IS NULL OR NEW.points > v_max) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'RP-08 : points supérieurs au maximum du barème';
  END IF;
  SELECT COUNT(*) INTO v_verrou
    FROM correction c
    JOIN note n ON n.copie_id = c.copie_id
    LEFT JOIN autorisation_modification_note a ON a.id = n.autorisation_courante_id
   WHERE c.id = NEW.correction_id
     AND n.verrouillee = 1
     AND (a.statut IS NULL OR a.statut <> 'ACCORDEE');
  IF v_verrou > 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'RG-30 : note verrouillée';
  END IF;
END$$

-- RG-30 : une note verrouillée ne change qu'avec une autorisation accordée --------
CREATE TRIGGER trg_note_verrouillee
BEFORE UPDATE ON note
FOR EACH ROW
BEGIN
  DECLARE v_statut VARCHAR(10);
  IF OLD.verrouillee = 1 AND NOT (NEW.valeur <=> OLD.valeur) THEN
    SELECT statut INTO v_statut FROM autorisation_modification_note
     WHERE id = NEW.autorisation_courante_id AND note_id = NEW.id;
    IF v_statut IS NULL OR v_statut <> 'ACCORDEE' THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'RG-30 : modification d''une note verrouillée sans autorisation formelle';
    END IF;
  END IF;
  IF OLD.verrouillee = 1 AND NEW.verrouillee = 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'RG-30 : une note verrouillée ne se déverrouille pas';
  END IF;
  IF NOT (NEW.valeur <=> OLD.valeur) THEN
    INSERT INTO historique_modification (etablissement_id, table_nom, ligne_id, avant, apres)
    VALUES (NEW.etablissement_id, 'note', NEW.id,
            JSON_OBJECT('valeur', OLD.valeur), JSON_OBJECT('valeur', NEW.valeur));
  END IF;
END$$

-- Journal d'audit en ajout seul ------------------------------------------------------
CREATE TRIGGER trg_audit_pas_de_modification
BEFORE UPDATE ON journal_audit
FOR EACH ROW
BEGIN
  SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Journal d''audit : modification interdite';
END$$

CREATE TRIGGER trg_audit_pas_de_suppression
BEFORE DELETE ON journal_audit
FOR EACH ROW
BEGIN
  SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Journal d''audit : suppression interdite';
END$$

DELIMITER ;

-- ---------- Vues statistiques (F-81, F-99) — calculées sur les données réelles ------

CREATE OR REPLACE VIEW v_production_par_discipline AS
SELECT d.etablissement_id,
       d.annee_id,
       d.discipline_id,
       d.statut,
       COUNT(*) AS nb_documents
  FROM document d
 GROUP BY d.etablissement_id, d.annee_id, d.discipline_id, d.statut;

CREATE OR REPLACE VIEW v_documents_en_attente AS
SELECT v.etablissement_id,
       vd.document_id,
       v.etape_id,
       v.echeance,
       (v.echeance < UTC_TIMESTAMP(6)) AS en_retard
  FROM validation v
  JOIN version_document vd ON vd.id = v.version_id
 WHERE v.decision = 'EN_ATTENTE';

-- Taux de couverture : part des chapitres du programme ayant au moins un document
-- validé ou publié pour l'établissement et l'année (définition à confirmer : AMB-06).
CREATE OR REPLACE VIEW v_couverture_programme AS
SELECT a.etablissement_id,
       a.id AS annee_id,
       ch.discipline_id,
       COUNT(DISTINCT ch.id) AS nb_chapitres,
       COUNT(DISTINCT CASE WHEN d.id IS NOT NULL THEN ch.id END) AS nb_chapitres_couverts
  FROM annee_academique a
  JOIN chapitre ch
    ON ch.etablissement_id IS NULL OR ch.etablissement_id = a.etablissement_id
  LEFT JOIN document_chapitre dc ON dc.chapitre_id = ch.id
  LEFT JOIN document d
    ON d.id = dc.document_id
   AND d.etablissement_id = a.etablissement_id
   AND d.annee_id = a.id
   AND d.statut IN ('VALIDE','PUBLIE','ARCHIVE')
 GROUP BY a.etablissement_id, a.id, ch.discipline_id;

CREATE OR REPLACE VIEW v_ventes AS
SELECT c.etablissement_id,
       DATE_FORMAT(t.confirmee_le, '%Y-%m') AS periode,
       lc.entree_id,
       COUNT(*)              AS nb_ventes,
       SUM(lc.prix_unitaire * lc.quantite) AS chiffre_affaires,
       c.devise
  FROM transaction_paiement t
  JOIN commande c        ON c.id = t.commande_id
  JOIN ligne_commande lc ON lc.commande_id = c.id
 WHERE t.statut IN ('CONFIRMEE','REMBOURSEE_PARTIELLEMENT')
 GROUP BY c.etablissement_id, periode, lc.entree_id, c.devise;
