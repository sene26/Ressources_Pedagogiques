# Plateforme intelligente de gestion des documents pédagogiques

Plateforme multi-établissements de création, validation, diffusion, commercialisation, correction et archivage des documents pédagogiques, du primaire à l'université — conçue pour le contexte sénégalais et paramétrable pour d'autres systèmes éducatifs.

> **État : sprint 1 (socle technique) écrit, en attente de sa première exécution en CI sur MariaDB.** Voir `PROJECT_STATUS.md` pour ce qui a été vérifié et ce qui ne l'a pas encore été.

## Documents de référence

- Cahier des charges : `documentation/analyse/Cahier_des_charges.docx` (60 exigences F-01 à F-116 : 26 M, 28 S, 6 C)
- Prompt maître du projet (cadrage technique) : fourni par la maîtrise d'ouvrage

## Dossier d'analyse et de conception (phase 1)

| # | Livrable demandé (PM §25) | Fichier |
|---|---|---|
| 1 | Synthèse de la compréhension du projet | `documentation/analyse/01-synthese-et-cartographie.md` §1 |
| 2 | Cartographie des onze modules (+ processus métier) | `documentation/analyse/01-synthese-et-cartographie.md` §2 |
| 3 | Exigences fonctionnelles et non fonctionnelles | `documentation/analyse/02-exigences.md` |
| 4 | Règles de gestion | `documentation/analyse/03-regles-de-gestion.md` |
| 5 | Matrice de traçabilité | `REQUIREMENTS_TRACEABILITY.md` |
| 6 | Architecture technique | `documentation/architecture/04-architecture-technique.md` |
| 7 | Architecture multi-établissements | `documentation/architecture/05-multi-etablissements.md` |
| 8 | Matrice des rôles et permissions | `documentation/security/06-matrice-roles-permissions.md` |
| 9 | Diagrammes UML (Mermaid) | `documentation/uml/01` à `06` (cas d'utilisation + 11 fiches, classes, 15 séquences, activités, états, composants, déploiement) |
| 10 | Modèle conceptuel de données | `documentation/database/07-modele-donnees.md` §2 |
| 11 | Modèle physique MariaDB | `documentation/database/mpd/*.sql` + `07-modele-donnees.md` §3–4 + `08-dictionnaire-donnees.md` |
| 12 | Arborescence du projet | `documentation/architecture/04-architecture-technique.md` §9 |
| 13 | Maquettes des principales interfaces | `documentation/maquettes/maquettes-interfaces.html` (ouvrir dans un navigateur) |
| 14 | Backlog produit priorisé | `documentation/gestion-projet/10-backlog.md` |
| 15 | Plan de développement par sprints | `documentation/gestion-projet/11-plan-sprints.md` |
| 16 | Risques | `documentation/gestion-projet/12-risques.md` |
| 17 | Décisions et ambiguïtés à valider | `documentation/gestion-projet/13-ambiguites.md` |

## Démarrage en développement

```bash
cp .env.example .env            # puis remplacer toutes les valeurs « remplacer »
docker compose up --build       # MariaDB, Redis, stockage S3, OpenSearch, API, workers, front-end
docker compose exec backend python manage.py creer_donnees_demo   # données fictives
```

- Front-end : http://localhost:5173 · API : http://localhost:8000/api/v1/ · documentation OpenAPI : http://localhost:8000/api/v1/docs/ · e-mails de test : http://localhost:8025
- Tests back-end (sur MariaDB) : `docker compose exec backend pytest`
- Sauvegarde et test de restauration : `database/scripts/sauvegarder.sh`, `database/scripts/verifier_restauration.sh`

## Pile technique visée (à confirmer : décision D-01)

React + TypeScript + Vite + Tailwind (PWA) · Django 5.2 LTS + DRF · Celery + Redis · **MariaDB 11.8 LTS** · stockage objet S3 · OpenSearch · Flutter (Android) · Docker Compose, Nginx, Gunicorn · GitHub Actions.

## Scripts de contrôle de la documentation

```bash
python3 scripts/verifier_modele_sql.py documentation/database/mpd      # cohérence tables / colonnes / FK / index
python3 scripts/gen_dictionnaire.py documentation/database/mpd documentation/database/08-dictionnaire-donnees.md
python3 scripts/gen_tracabilite.py REQUIREMENTS_TRACEABILITY.md
bash scripts/verifier_mermaid.sh documentation/**/*.md                 # nécessite @mermaid-js/mermaid-cli (mmdc)
```
