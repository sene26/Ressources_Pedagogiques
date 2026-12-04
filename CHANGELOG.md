# CHANGELOG

Format inspiré de « Keep a Changelog ». Les versions suivent les phases du projet jusqu'à la première version applicative.

## [0.3.0-sprint2] — 2026-12-04

### Ajouté
- Double authentification TOTP obligatoire pour administrateurs, valideurs et gestionnaires financiers (RG-40) : activation par QR code, codes de secours, anti-rejeu, secret chiffré, réinitialisation par l'administrateur.
- Mot de passe oublié et activation des nouveaux comptes par lien e-mail à usage unique ; sessions fermées après changement.
- Gestion des comptes de l'établissement : création ou rattachement d'un compte existant, rôles, suspension.
- Import de comptes CSV / Excel avec simulation et rapport ligne par ligne.
- Front-end : connexion en deux étapes, mot de passe oublié, page Comptes.

### Vérifié en CI
- 46 tests purs, 60 tests d'intégration sur MariaDB 11.8 (couverture 90 %), restauration conforme, build front-end.

## [0.2.0-sprint1] — 2026-12-04

### Ajouté
- Back-end Django 5.2 : noyau multi-établissements (contexte, modèles filtrés, en-tête X-Etablissement), moteur d'autorisation, outbox, établissements et paramètres, comptes et rôles, authentification JWT avec rafraîchissement rotatif, journal d'audit chaîné en ajout seul, migrations, commandes de référentiels et de données fictives.
- Front-end React : connexion, coque applicative, sélecteur d'établissement, FR/EN, thème sombre, établissements, paramètres.
- Infrastructure : Docker Compose (dev et prod), configuration et comptes MariaDB, sauvegarde / restauration / test de restauration, Nginx, CI GitHub Actions sur MariaDB 11.8.
- Tests : 31 tests purs (exécutés), 45 tests d'intégration et 4 tests front-end (écrits, à exécuter en CI).

### Corrigé
- Portée d'une énumération dans un `Meta` de modèle, gestionnaires des modèles locaux dans les migrations, test de tâche Celery, règles Ruff.

### Vérifié en CI
- Migrations, 34 tests d'intégration sur MariaDB 11.8 (couverture 91 %), restauration de sauvegarde conforme, build front-end.

## [0.1.0-conception] — 2026-12-04

### Ajouté
- Dossier d'analyse et de conception (17 livrables de la phase 1) : synthèse, cartographie des modules et des processus, exigences, règles de gestion, matrice de traçabilité, architecture technique et multi-établissements, matrice des rôles, diagrammes UML Mermaid, MCD, modèle physique MariaDB, dictionnaire des données, maquettes, backlog, plan de sprints, risques, décisions et ambiguïtés.
- Scripts de contrôle : cohérence du modèle SQL, génération du dictionnaire et de la matrice de traçabilité, rendu des diagrammes.
