# PROJECT_STATUS

_Dernière mise à jour : 4 décembre 2026_

## État général

- **Phase 1 — Analyse et conception** : livrée (`documentation/`).
- **Phase 2 — Socle technique, sprint 1** : **code écrit, pas encore exécuté sur MariaDB.**
- Décisions D-01 à D-08 : propositions par défaut retenues au démarrage (MariaDB 11.8 LTS, Django 5.2 LTS, stockage objet en API S3 pure — SeaweedFS en développement —, multi-tenant en base partagée). Elles restent révisables.

## Contrainte de l'environnement de rédaction

Le sprint 1 a été écrit dans un environnement **sans accès réseau pour pip/npm** et **sans MariaDB ni Django installés**. Conséquences :

| Élément | État |
|---|---|
| Migrations Django | **Écrites à la main** ; la CI exécute `makemigrations --check` pour détecter tout écart avec les modèles |
| Fichiers de dépendances verrouillés (`requirements/*.txt`, `package-lock.json`) | **Non générés** : seuls les fichiers `.in` / `package.json` (plages de versions) existent. À produire avec `pip-compile --generate-hashes` et `npm install` au premier lancement, puis à committer |
| Tests d'intégration (MariaDB) et tests front-end | **Écrits, non exécutés** |
| Docker Compose | **Écrit, non lancé** |

Rien de ce qui précède ne doit être considéré comme validé tant que la CI GitHub (job « Back-end », service MariaDB 11.8) n'est pas passée au vert.

## Ce qui a réellement été vérifié

| Vérification | Résultat |
|---|---|
| Tests purs `backend/tests_purs` (contexte d'établissement, moteur d'autorisation, chaîne d'audit, catalogue de paramètres), Python 3.13, sans Django | **31 réussis** |
| Compilation de tous les fichiers Python du back-end (`py_compile`) | 81 fichiers sans erreur de syntaxe |
| Imports internes (`from apps… import …`) : chaque nom importé existe dans le module visé | 0 erreur |
| Front-end : analyse syntaxique des fichiers TS/TSX (compilateur TypeScript, **sans** vérification de types faute de `@types/react`) | 0 erreur |
| Traductions FR/EN : mêmes clés, toutes les clés utilisées existent | Conforme |
| Scripts shell (`bash -n`), YAML (Compose, CI) | Conformes |
| Modèle SQL de conception (`scripts/verifier_modele_sql.py`) | 0 erreur |

## Sprint 1 — contenu livré (code)

**Back-end Django** (`backend/`)
- Configuration par environnement (`dev`, `test`, `prod`), secrets lus dans l'environnement, MariaDB `utf8mb4` / `READ COMMITTED`, Argon2id, CORS, en-têtes de sécurité, Celery + Redis.
- `core` : contexte d'établissement (`contextvars`), `TenantScopedModel` (filtrage automatique, exception sans contexte, établissement immuable), résolution de l'en-tête `X-Etablissement` avec vérification d'appartenance et journalisation des refus, moteur d'autorisation unique (refus par défaut, règles nominatives seules sur le confidentiel — RP-02), outbox transactionnelle avec `SKIP LOCKED`, base des tâches Celery liées à un établissement, gestion d'erreurs (déclencheurs MariaDB → 409), santé, adresse IP réelle derrière Nginx.
- `institutions` : pays, régions, types, établissements (API selon les rôles), paramètres institutionnels typés et bornés, commandes `charger_referentiels` (14 régions du Sénégal) et `creer_donnees_demo` (données fictives, refusée hors développement).
- `accounts` : utilisateur personnalisé (identifiant e-mail ou téléphone), 9 rôles système (migration de données), appartenances multi-établissements, affectations de rôles par périmètre, consentements, connexion par JWT d'accès 10 min + jeton de rafraîchissement opaque, rotatif, haché, avec révocation de la famille en cas de réutilisation.
- `audit` : journal d'audit chaîné SHA-256 en ajout seul (déclencheurs MariaDB), commande de vérification d'intégrité, journal des connexions, événements de sécurité, historique des modifications.
- 34 tests d'intégration écrits (isolation entre établissements, authentification, permissions, audit, outbox, santé, schéma OpenAPI, moteur MariaDB).

**Front-end** (`frontend/`) : Vite + React 19 + TypeScript + Tailwind 4, TanStack Query, React Hook Form, i18next (FR/EN), mode clair/sombre ; connexion, reprise de session, sélecteur d'établissement, tableau de bord des rôles, gestion des établissements (création par l'administrateur plateforme), paramètres de l'établissement ; 4 tests Vitest du client API.

**Infrastructure** : Docker Compose de développement (MariaDB 11.8, Redis, SeaweedFS S3, OpenSearch, Mailpit, back-end, worker, beat, front-end), surcouche de production (aucun port de données exposé, migrations en job séparé avec le compte migrateur, API avec le compte applicatif sans DDL, Nginx HTTPS), configuration MariaDB (binlog pour restauration à un instant donné), création des comptes à privilèges limités, scripts de sauvegarde / restauration / test de restauration, `.env.example`, CI GitHub Actions.

## Fonctionnalités opérationnelles

Aucune n'est déclarée opérationnelle tant que la CI n'a pas tourné. Exigences touchées : F-01 (partiel), F-03 (partiel), EP-01, EP-02, EP-04 (partiel), EP-06 (modèle seulement), ENF-05 (scripts), ENF-09 (FR/EN), ENF-11 (CI).

## Fonctionnalités restantes

Tout le reste du backlog. Prochain sprint (S2) : réinitialisation du mot de passe par e-mail, double authentification TOTP obligatoire pour AP/AE/VP/GF, gestion des comptes et import CSV/Excel.

## Anomalies et points ouverts

- 2FA **non encore imposée** : un profil qui l'exige peut aujourd'hui se connecter avec le seul mot de passe (prévu au S2 ; ne pas ouvrir la plateforme à de vrais utilisateurs avant).
- Image `chrislusf/seaweedfs:latest` non épinglée : épingler une version au premier lancement.
- MinIO non utilisé (décision D-02) : écart assumé au prompt maître, à confirmer.

## Prochaines étapes

1. Pousser sur GitHub et faire passer la CI ; corriger ce qu'elle révèle (migrations, lint, types TypeScript).
2. Générer et committer les fichiers verrouillés (`pip-compile --generate-hashes`, `package-lock.json`).
3. Sprint 2.
