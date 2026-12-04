# 04 — Architecture technique détaillée

> Livrables 6 et 12. Les choix imposés par le prompt maître (PM §3) prévalent sur les choix indicatifs du CDC §7.1. Les écarts sont signalés.

## 1. Principes directeurs

1. **Trois couches strictement séparées** [CDC §7, PM §3] : présentation (web, mobile, LMS) → API REST unique → données. Les clients ne parlent qu'à l'API ; aucun client n'accède directement à MariaDB, MinIO ou OpenSearch.
2. **Monolithe modulaire** [PM §3] : un seul déploiement Django, découpé en applications métier qui communiquent par des **interfaces de service** explicites (`services.py`) et des **événements de domaine** — jamais par import direct des modèles d'une autre application pour écrire. Chaque application pourra devenir un service indépendant sans réécrire ses appelants.
3. **MariaDB est la source de vérité** [PM §3.4]. OpenSearch, Redis et les caches mobiles sont des **projections reconstructibles**.
4. **Sécurité par défaut** : tout est refusé sauf autorisation explicite ; toute autorisation est évaluée côté serveur par un moteur unique (§5).
5. **Rien de fictif** [PM §21] : un service externe non configuré (paiement, SMS, IA, HTR) renvoie un état explicite `SERVICE_NON_CONFIGURE`, jamais un faux résultat.

## 2. Vue en couches

```mermaid
flowchart TB
    subgraph C["Couche présentation"]
        WEB["Application web React + TypeScript (PWA)"]
        MOB["Application mobile Flutter (Android, iOS ultérieur)"]
        LMS["LMS externes (LTI 1.3) — V2"]
        SCO["Logiciels de scolarité (API sortante)"]
    end
    subgraph A["Couche métier — monolithe modulaire Django"]
        NGX["Nginx : TLS, limitation de débit, fichiers statiques"]
        API["Django REST Framework /api/v1 (Gunicorn)"]
        AUTHZ["Moteur d'autorisation (RBAC + périmètres + droits objet)"]
        TEN["Contexte d'établissement (tenant)"]
        APPS["Applications métier"]
        WRK["Workers Celery : conversion, OCR, antivirus, exports, indexation, notifications, IA, paiements"]
        BEAT["Celery Beat : publications programmées, déverrouillages, relances, purges"]
    end
    subgraph D["Couche données"]
        MDB[("MariaDB 11.8 LTS — InnoDB, utf8mb4<br/>source de vérité")]
        MIN[("MinIO — objets privés<br/>fichiers, versions, copies")]
        OSE[("OpenSearch — index plein texte<br/>projection filtrée par droits")]
        RED[("Redis — cache, verrous, file Celery")]
    end
    WEB & MOB & LMS -->|HTTPS JSON| NGX --> API
    API --> TEN --> AUTHZ --> APPS
    APPS --> MDB
    APPS -->|URL présignées courtes| MIN
    APPS --> OSE
    APPS --> RED
    RED --> WRK
    BEAT --> RED
    WRK --> MDB & MIN & OSE
    APPS -->|webhooks signés| SCO
```

## 3. Choix techniques et versions

Les versions exactes seront **verrouillées au sprint 1** (fichiers `requirements/*.txt` avec empreintes, `package-lock.json`, `pubspec.lock`). Le tableau fixe les lignes de version visées.

| Composant | Choix | Version visée | Justification |
|---|---|---|---|
| Base de données | **MariaDB** | **11.8 LTS** (maintenue jusqu'en juin 2028) | Imposé [PM §3.3]. 11.8 est une LTS largement packagée ; 12.3 LTS (mai 2026) est possible mais moins éprouvée avec Django 5.2 |
| Moteur / encodage | InnoDB, `utf8mb4`, collation `utf8mb4_unicode_520_ci` ou `uca1400` | — | Transactions ACID, FK ; utf8mb4 indispensable pour l'arabe et les caractères pulaar |
| Langage serveur | Python | 3.12 | Supporté par Django 5.2 et 6.x |
| Framework | **Django 5.2 LTS** + Django REST Framework | 5.2.x | LTS avec correctifs de sécurité jusqu'en avril 2028 ; supporte MariaDB ≥ 10.5. Migration planifiée vers la LTS suivante (6.2, prévue en avril 2027) pendant la maintenance |
| Pilote | `mysqlclient` | dernière stable | Pilote recommandé par Django pour MySQL/MariaDB [PM §3.3] |
| Tâches | Celery + Redis | dernières stables | [PM §3.2] |
| API doc | drf-spectacular (OpenAPI 3) + Swagger UI | — | Schéma généré, validé en CI |
| Authentification | JWT court (accès 10 min) + jeton de rafraîchissement rotatif en cookie `HttpOnly; Secure; SameSite=Strict` (web) / stockage sécurisé (mobile) ; TOTP (django-otp) | — | Web et mobile avec un seul mécanisme ; 2FA RG-40 |
| Hachage | Argon2id (`argon2-cffi`) | — | [CDC §6] |
| Fichiers | Stockage objet **compatible S3** ; MinIO imposé [PM §3.4] — **décision à confirmer, voir encadré ci-dessous** | — | [CDC §7.1 : « stockage objet compatible S3 (MinIO) »] |
| Recherche | OpenSearch | 2.x ou 3.x stable | [PM §3.4] |
| Conversion / aperçu | LibreOffice (headless), Ghostscript, pdf2image | — | F-21 |
| OCR | Tesseract (fra, eng, ara) | 5.x | F-22 |
| Antivirus | ClamAV (clamd) | — | PM M3 |
| PDF / DOCX / Excel | WeasyPrint (HTML→PDF), python-docx, openpyxl, pypdf (filigrane) | — | Exports, filigranes |
| Front-end | React + TypeScript + Vite + Tailwind CSS | dernières stables | Imposé |
| Composants UI | **Radix UI / shadcn/ui** [PROP] | — | Composants accessibles (ARIA), personnalisables par thème d'établissement |
| Données client | TanStack Query, React Hook Form + Zod, React Router | — | Imposé |
| Éditeur | Tiptap (+ extension mathématique KaTeX) | v2/v3 stable | Imposé ; contenu en JSON versionnable |
| PDF / annotation | PDF.js + couche d'annotation sur canvas (**Konva** [PROP], gestion du stylet via Pointer Events) | — | Annotations vectorielles séparées de l'original (RP-09) |
| Graphiques | Recharts [PROP] | — | Simple, accessible avec tableaux alternatifs |
| i18n | i18next | — | FR/EN, ajout de langues sans code |
| PWA | Workbox (vite-plugin-pwa), IndexedDB (Dexie) | — | Hors ligne |
| Mobile | Flutter + Dart, SQLite (drift), `flutter_secure_storage` | stable | Imposé [PM §3.5] ; le CDC permettait Kotlin |
| Conteneurs | Docker, Docker Compose ; Nginx ; Gunicorn | — | Imposé |
| CI/CD | GitHub Actions | — | Dépôt GitHub existant |
| Supervision | Prometheus, Grafana, Loki ; Sentry (auto-hébergé ou GlitchTip) | — | ENF-05 |

> **⚠ Point de décision D-02 — Stockage objet.** L'édition communautaire de MinIO n'est plus maintenue : plus d'images ni de binaires officiels depuis octobre 2025, passage en mode maintenance le 3 décembre 2025, dépôt archivé en février 2026 ; des vulnérabilités ont été publiées depuis sur la dernière version communautaire. L'éditeur oriente vers ses offres AIStor (dont une édition gratuite sous licence propriétaire). Utiliser MinIO communautaire en production exposerait donc la plateforme — précisément sur les sujets d'examen — à des failles non corrigées, et contredirait la parade du CDC §8.5 (« technologies libres », pas de dépendance à un prestataire).
>
> **Proposition** : le code n'utilise **que l'API S3** (boto3 / django-storages), jamais d'API propre à MinIO ; le serveur de stockage devient un choix d'exploitation interchangeable. Trois options pour la production : (a) **Garage** ou **SeaweedFS** (libres, maintenus, auto-hébergeables), (b) MinIO AIStor (licence de l'éditeur), (c) un stockage S3 d'un hébergeur national. Le chiffrement applicatif des fichiers confidentiels (§6.1) rend ce choix neutre pour la confidentialité. Le verrouillage d'objet (WORM) cité au §6.1 doit alors être vérifié sur l'option retenue.

**Écart signalé** : le CDC §7.1 proposait PostgreSQL. MariaDB n'offre pas la sécurité au niveau des lignes (RLS) de PostgreSQL ; l'isolation entre établissements est donc garantie par l'application et par des contraintes MariaDB (voir `05-multi-etablissements.md`). Aucune fonction propre à PostgreSQL (`ArrayField`, `JSONB` avec opérateurs GIN, `django.contrib.postgres`, recherche plein texte PostgreSQL) ne sera utilisée.

## 4. Découpage en applications Django

L'arborescence indicative du PM §17 est conservée dans son esprit, avec quatre ajustements justifiés :

| Arborescence indicative | Proposition | Justification |
|---|---|---|
| `templates/` | **`doc_templates/`** | `templates` est le nom conventionnel des gabarits HTML Django : collision de noms et confusion |
| `repositories/` + `metadata/` | Fusionnés : référentiels pédagogiques dans **`academic/`**, métadonnées dans **`documents/`** | Les métadonnées sont des attributs du document (annexe 9.1) ; une application séparée créerait des dépendances circulaires |
| `examinations/` + `assessments/` | **`assessments/`** (évaluations, sujets, questions, banques, barèmes) + **`exam_security/`** (espace confidentiel, accès nominatifs, chiffrement, filigranes) | Sépare le contenu pédagogique de l'évaluation de la politique de sécurité, réutilisée aussi par le module 10 (filigrane acheteur) |
| — | **`core/`** (tenant, modèles de base, moteur d'autorisation, outbox), **`files/`** (stockage, antivirus, conversion, OCR), **`integrations/`** (scolarité, LTI, SCORM), **`exports/`** (PDF/DOCX/HTML) | Composants transverses nécessaires, absents de l'arborescence indicative |

Applications retenues (`backend/apps/`) :

| Application | Responsabilité | Modules CDC |
|---|---|---|
| `core` | Contexte d'établissement, `TenantScopedModel`, moteur d'autorisation `authz`, outbox d'événements, utilitaires | Transverse |
| `accounts` | Utilisateurs, authentification, 2FA, SSO, rôles, permissions, appartenances, consentements | M1 |
| `institutions` | Pays, régions, types, établissements, paramètres institutionnels, identité visuelle | M1 |
| `academic` | Années, cycles, niveaux, classes, groupes, départements, filières, formations, semestres, UE, EC, disciplines, chapitres, compétences, référentiels, affectations, rattachements | M1, M4 |
| `documents` | Documents, versions, auteurs, métadonnées, mots-clés, licences, commentaires | M2, M4, M6 |
| `doc_templates` | Modèles et entêtes institutionnels | M2 |
| `files` | Fichiers, téléversement résumable, antivirus, conversion, aperçu, OCR | M3 |
| `workflows` | Workflows, étapes, transitions, validations, signatures, historique des statuts | M6 |
| `sharing` | Partages, publications, bibliothèque ouverte, signalements | M7 |
| `search` | Indexation, requêtes filtrées par droits, favoris, historique | M5 |
| `exam_security` | Politique de confidentialité, accès nominatifs, chiffrement, filigranes, liens temporaires | M8 |
| `assessments` | Évaluations, sujets, questions, banques, barèmes, critères | M2, M11 |
| `grading` | Sessions de correction, copies, anonymat, affectations, annotations, points, notes, arbitrages, révisions, restitutions | M11 |
| `catalog` | Catalogue, modes d'accès, tarifs, packs, codes promotionnels | M10 |
| `payments` | Commandes, transactions, adaptateurs de paiement, confirmations, reçus, remboursements, droits de téléchargement, répartition | M10 |
| `ai` | Fournisseurs, modèles, traitements, propositions, validations humaines, similitudes, retours, recommandations | Couche IA |
| `notifications` | Notifications plateforme, e-mail, SMS (adaptateurs) | M6 (F-52) |
| `archives` | Clôture d'année, archivage, reconduction, durées de conservation | M9 |
| `analytics` | Tableaux de bord, rapports, vues SQL | M9, F-99 |
| `audit` | Journal d'audit, connexions, événements de sécurité, historique des modifications | Transverse |
| `integrations` | API scolarité, LTI, SCORM/IMS | F-111, F-63 |
| `exports` | Rendu PDF, DOCX, HTML, Dublin Core, LOM | F-10, F-31 |

Règle de dépendance : `core` ← `accounts`/`institutions`/`academic` ← `documents`/`files` ← `workflows`/`sharing`/`exam_security` ← `assessments`/`grading`/`catalog`/`payments` ← `ai`/`analytics`. Une application ne dépend jamais d'une application d'un niveau supérieur ; les remontées passent par des événements. Contrôle automatisé avec `import-linter` en CI [PROP].

## 5. Moteur d'autorisation

Un seul point de décision : `authz.check(user, action, resource, context)` retourne *autorisé* ou *refusé + motif*. Les vues DRF, les tâches Celery, la recherche et la génération d'URL présignées l'appellent toutes.

Évaluation dans cet ordre :

1. **Contexte d'établissement** : la ressource appartient-elle à l'établissement actif, et l'utilisateur y a-t-il une appartenance active ? (sinon refus, sauf ressource de la bibliothèque ouverte).
2. **Politique de confidentialité** : si la ressource est *confidentielle* (sujet ou corrigé non publié, copie, note), seuls les **droits nominatifs** comptent (auteur, valideur désigné, correcteur désigné). Aucun rôle global — y compris administrateur plateforme — ne les remplace (RP-02).
3. **Rôles et périmètres** (RBAC) : `AffectationRole(utilisateur, rôle, établissement, type_périmètre, id_périmètre)` ; le périmètre peut être l'établissement, un département, une filière, une classe, une discipline, une UE/EC.
4. **Droits explicites sur l'objet** : auteur/co-auteur, partage, publication ciblée, achat.
5. **Statut** de l'objet : la machine à états restreint les actions (ex. aucune modification d'une version soumise).

Les décisions *refusées* sur ressources confidentielles produisent un `EvenementSecurite` (RP-05).

## 6. Flux de données critiques

### 6.1 Fichiers (MinIO)

- Un seul bucket privé par environnement ; clés d'objet `t/{uuid_etablissement}/{domaine}/{uuid_objet}/{uuid_version}` (jamais de nom de fichier d'origine dans la clé).
- Téléversement : le client obtient une URL présignée **après** autorisation ; l'objet arrive dans une zone `quarantaine/` ; le worker vérifie type MIME réel, taille, antivirus, calcule le SHA-256, puis déplace l'objet. Avant cela, le fichier n'est pas consultable.
- Téléchargement : URL présignée de **60 s** maximum, générée après `authz.check` ; aucune URL permanente.
- **Fichiers confidentiels** (sujets, corrigés, copies) : chiffrement applicatif AES-256-GCM par enveloppe (clé de données par fichier, chiffrée par une clé maîtresse hors de MinIO et hors de MariaDB, fournie par un gestionnaire de secrets). Un administrateur MinIO ou un accès disque ne donne donc pas accès au contenu.
- Original et copie annotée sont deux objets distincts ; l'original est en lecture seule (verrouillage d'objet MinIO en mode *governance*) (RP-09).

### 6.2 Synchronisation MariaDB → OpenSearch (fiable)

Patron **outbox transactionnelle** :

1. Dans la même transaction que la modification métier, une ligne est insérée dans `outbox_evenement` (type, id d'agrégat, établissement, charge utile).
2. Un worker lit l'outbox par lots (`SELECT … FOR UPDATE SKIP LOCKED`, disponible dans MariaDB ≥ 10.6), indexe, puis marque la ligne traitée.
3. Une tâche quotidienne de **réconciliation** compare les empreintes (id, version, statut, ACL) entre MariaDB et l'index et corrige les écarts.
4. Les documents confidentiels non publiés sont indexés **sans contenu ni extrait**, avec une ACL nominative stricte — ou pas du tout selon le paramètre de l'établissement [PROP : pas du tout par défaut].

Chaque document indexé porte `etablissement_id`, `statut`, `confidentialite`, `acl_lecture` (liste de principaux : `u:<id>`, `classe:<id>`, `ue:<id>`, `groupe:<id>`, `etab:<id>`, `public`). La requête de recherche ajoute toujours un filtre `terms` sur les principaux de l'utilisateur, calculés côté serveur ; facettes et suggestions sont calculées sur ce sous-ensemble filtré.

### 6.3 Traitements asynchrones

Chaque tâche Celery reçoit `etablissement_id` et `utilisateur_id` et **réévalue l'autorisation** au moment de son exécution. Files séparées : `default`, `fichiers` (conversion, OCR, antivirus), `index`, `notifications`, `paiements` (priorité haute), `ia` (isolée, débit limité).

### 6.4 Paiements

Interface `PaymentProvider` (`initier`, `verifier`, `authentifier_notification`, `rembourser`) avec un adaptateur par agrégateur (PayDunya, PayTech, CinetPay) et un adaptateur `Sandbox` **interdit en production** (contrôle au démarrage). La notification (webhook) est authentifiée (signature/secret selon le prestataire), puis le statut est **revérifié par appel serveur à serveur** avant tout déblocage. Contrainte UNIQUE sur (fournisseur, référence externe) et clé d'idempotence par commande.

### 6.5 Couche IA

Interface `AIProvider` (`generer`, `evaluer_reponse`, `transcrire`, `comparer`) ; adaptateurs : API distante, modèle open source auto-hébergé, service HTR spécialisé. Pipeline obligatoire : **anonymisation → contrôle de la politique de transfert de l'établissement → appel → stockage de la proposition avec métadonnées (modèle, version, date, coût) → validation humaine**. Le résultat d'un traitement est toujours une `PropositionIA`, jamais une écriture directe dans une note ou un document.

## 7. Diagramme de composants

Voir `documentation/uml/06-composants-deploiement.md`.

## 8. Environnements

| Environnement | Usage | Particularités |
|---|---|---|
| `dev` | Poste développeur | Docker Compose complet ; prestataires en mode sandbox ; e-mails capturés (Mailpit) |
| `test` / CI | Tests automatisés | **MariaDB réelle** dans les tests d'intégration (pas SQLite) [PM §9] ; services éphémères |
| `staging` (recette) | Recette, pilote | Données fictives ; identifiants sandbox des prestataires |
| `prod` | Production | Secrets externes ; MariaDB, Redis, MinIO, OpenSearch non exposés à Internet [PM §16] ; sandbox de paiement interdit |

## 9. Arborescence du projet (livrable 12)

```text
pedagogical-platform/
├── backend/
│   ├── config/                    # settings/{base,dev,test,staging,prod}.py, urls, celery, asgi/wsgi
│   ├── apps/
│   │   ├── core/                  # tenant, authz, outbox, modèles de base
│   │   ├── accounts/
│   │   ├── institutions/
│   │   ├── academic/
│   │   ├── documents/
│   │   ├── doc_templates/
│   │   ├── files/
│   │   ├── workflows/
│   │   ├── sharing/
│   │   ├── search/
│   │   ├── exam_security/
│   │   ├── assessments/
│   │   ├── grading/
│   │   ├── catalog/
│   │   ├── payments/
│   │   │   └── providers/         # paydunya.py, paytech.py, cinetpay.py, sandbox.py
│   │   ├── ai/
│   │   │   └── providers/
│   │   ├── notifications/
│   │   │   └── channels/          # email.py, sms/…
│   │   ├── archives/
│   │   ├── analytics/
│   │   ├── audit/
│   │   ├── integrations/
│   │   └── exports/
│   │       # chaque application : models.py, services.py, policies.py, serializers.py,
│   │       # views.py, urls.py, tasks.py, events.py, migrations/, tests/
│   ├── tests/                     # tests transverses : isolation, sécurité, end-to-end API
│   ├── requirements/              # base.txt, dev.txt, prod.txt (versions verrouillées + hashes)
│   ├── manage.py
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/                   # fournisseurs, routeur, thème
│   │   ├── components/            # design system (ui/), composants partagés
│   │   ├── layouts/
│   │   ├── features/              # un dossier par domaine : documents, validation, grading…
│   │   ├── pages/
│   │   ├── services/              # client API généré depuis OpenAPI
│   │   ├── hooks/
│   │   ├── routes/
│   │   ├── types/
│   │   ├── locales/               # fr/, en/
│   │   ├── offline/               # service worker, IndexedDB, file de synchronisation
│   │   └── utils/
│   ├── tests/                     # Vitest, Playwright (e2e), axe
│   └── Dockerfile
├── mobile/
│   ├── lib/ (core/, data/, features/, sync/)
│   ├── assets/
│   └── test/
├── database/
│   ├── initialization/            # 00-init-users.sql (comptes admin/app), my.cnf
│   ├── seeds/                     # référentiels Sénégal, données fictives
│   ├── backups/                   # (ignoré par Git)
│   └── scripts/                   # backup.sh, restore.sh, verify-restore.sh
├── infrastructure/
│   ├── nginx/  ├── mariadb/  ├── redis/  ├── minio/  ├── opensearch/  ├── clamav/
│   └── monitoring/                # prometheus, grafana, loki
├── documentation/
│   ├── analyse/  ├── architecture/  ├── uml/  ├── database/  ├── security/
│   ├── maquettes/  ├── gestion-projet/  ├── api/  ├── installation/  └── user-guides/
├── scripts/
├── .github/workflows/             # ci.yml, security.yml, deploy.yml
├── docker-compose.yml
├── docker-compose.override.yml    # dev
├── docker-compose.prod.yml
├── .env.example
├── .gitignore
├── README.md
├── PROJECT_STATUS.md
├── REQUIREMENTS_TRACEABILITY.md
└── CHANGELOG.md
```
