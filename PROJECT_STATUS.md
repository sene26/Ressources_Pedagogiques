# PROJECT_STATUS

_Dernière mise à jour : 4 décembre 2026_

## État général

- **Phase 1 — Analyse et conception** : livrée (`documentation/`).
- **Phase 2 — Socle technique, sprint 1** : **terminé et validé par la CI sur MariaDB 11.8** (PR #1).
- **Sprint 2 — comptes et double authentification** : **terminé et validé par la CI** (PR #2, empilée sur #1) : 46 tests purs, 60 tests d'intégration sur MariaDB, couverture 90 %, restauration conforme, build front-end.
- Décisions D-01 à D-08 : propositions par défaut retenues au démarrage (MariaDB 11.8 LTS, Django 5.2 LTS, stockage objet en API S3 pure — SeaweedFS en développement —, multi-tenant en base partagée). Elles restent révisables.

## Contrainte de l'environnement de rédaction

Le sprint 1 a été écrit dans un environnement **sans accès réseau pour pip/npm** et **sans MariaDB ni Django installés**. Conséquences :

| Élément | État |
|---|---|
| Migrations Django | Écrites à la main, confirmées conformes par `makemigrations --check` en CI |
| Fichiers de dépendances verrouillés (`requirements/*.txt`, `package-lock.json`) | **Non générés** : seuls les fichiers `.in` / `package.json` (plages de versions) existent. À produire avec `pip-compile --generate-hashes` et `npm install` au premier lancement, puis à committer |
| Tests d'intégration (MariaDB) et tests front-end | Exécutés en CI : voir ci-dessous |
| Docker Compose | **Écrit, non lancé** |

**Mise à jour : la CI GitHub est passée au vert** après trois corrections (variable hors de portée dans un `Meta` de modèle, gestionnaires des modèles locaux à déclarer dans les migrations, test de tâche Celery) et la mise en conformité Ruff.

| Contrôle CI (MariaDB 11.8, Python 3.12, Node 22) | Résultat |
|---|---|
| `makemigrations --check` puis `migrate` (25 migrations, dont déclencheurs) | OK |
| Tests purs | 31 réussis |
| Tests d'intégration sur MariaDB | **34 réussis**, couverture du code métier **91 %** (seuil 70 %) |
| Vérification d'intégrité du journal d'audit | OK |
| Sauvegarde → restauration → comparaison (CHECKSUM de chaque table, déclencheurs) | **Restauration conforme** |
| Ruff, contrats d'imports | OK |
| Front-end : vérification des types, tests Vitest, build Vite | OK |

Restent non vérifiés : le lancement complet de Docker Compose (services SeaweedFS, OpenSearch, Nginx) et les fichiers de dépendances verrouillés.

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

Validées par les tests en CI : isolation entre établissements, connexion et jetons, gestion des établissements et des paramètres, journal d'audit, sauvegarde/restauration. Exigences touchées : F-01 (partiel), F-02, F-03 (sauf SMS), RG-40, EP-01, EP-02, EP-04 (partiel), EP-06 (modèle seulement), ENF-05, ENF-09 (FR/EN), ENF-11.

## Fonctionnalités restantes

Tout le reste du backlog. Prochain sprint (S3) : structures pédagogiques (cycles, niveaux, classes, départements, filières, UE, EC), années académiques, affectation des enseignants (F-05), rattachement des apprenants et des parents, consentements, chargement des référentiels.

## Anomalies et points ouverts

- 2FA : imposée depuis le sprint 2 pour AP, AE, valideurs et gestionnaires financiers.
- SMS : aucune passerelle contractualisée ; les comptes sans e-mail ne reçoivent pas encore de lien d'activation (l'interface le signale).
- Import de comptes synchrone (5 000 lignes, 5 Mo au maximum) ; passage en tâche de fond si les volumes réels l'exigent.
- Image `chrislusf/seaweedfs:latest` non épinglée : épingler une version au premier lancement.
- MinIO non utilisé (décision D-02) : écart assumé au prompt maître, à confirmer.

## Prochaines étapes

1. Générer et committer les fichiers verrouillés (`pip-compile --generate-hashes`, `package-lock.json`).
2. Fusionner les PR #1 et #2 dans `main` après relecture.
3. Sprint 3.
