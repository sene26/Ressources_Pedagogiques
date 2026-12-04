-- =============================================================================
-- Modèle physique MariaDB — Plateforme de gestion des documents pédagogiques
-- Fichier 00 : base de données et conventions
-- Cible : MariaDB 11.8 LTS, InnoDB, utf8mb4
--
-- STATUT : proposition de conception (phase 1). Ce script n'a PAS encore été
-- exécuté sur un serveur MariaDB. À partir du sprint 1, la source de référence
-- du schéma devient les migrations Django ; ce script sert de spécification et
-- un contrôle CI comparera le schéma produit par les migrations à ce modèle.
--
-- Conventions :
--   * clé primaire technique  : id BIGINT UNSIGNED AUTO_INCREMENT
--   * identifiant exposé (API): uuid UUID (type natif MariaDB >= 10.7)
--   * tables locales          : etablissement_id NOT NULL, en tête des index
--   * dates                   : DATETIME(6) en UTC
--   * énumérations            : VARCHAR + CHECK (cohérent avec les choices Django)
--   * JSON                    : type JSON (alias LONGTEXT) + CHECK JSON_VALID
--   * montants                : DECIMAL(14,2) + devise CHAR(3), jamais FLOAT
--   * suppression             : ON DELETE RESTRICT par défaut ; jamais de CASCADE
--                               sur l'historique (versions, validations, notes,
--                               transactions, journaux)
-- =============================================================================

CREATE DATABASE IF NOT EXISTS plateforme_pedagogique
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_520_ci;

USE plateforme_pedagogique;

SET NAMES utf8mb4;
SET time_zone = '+00:00';
SET sql_mode = 'STRICT_TRANS_TABLES,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';
