# 02 — Analyse des exigences fonctionnelles et non fonctionnelles

> Livrable 3. Chaque exigence du CDC est reprise avec sa priorité MoSCoW **inchangée**, une interprétation et un critère d'acceptation vérifiable. Les ajouts du prompt maître sont identifiés séparément (préfixe **EP-**), avec la priorité que nous proposons.
>
> Priorités : **M** = indispensable en V1 · **S** = souhaitable en V1 · **C** = version ultérieure.

## 1. Exigences fonctionnelles du cahier des charges (60)

### Module 1 — Gestion des utilisateurs et des structures [CDC §4.1]

| Réf. | Exigence (résumé) | Prio. | Interprétation et critère d'acceptation |
|---|---|---|---|
| F-01 | Créer et gérer établissements, cycles, classes, filières, départements, UE et EC | M | CRUD complet des structures, hiérarchie Pays → Région → Établissement → Cycle → Niveau → Classe (primaire/moyen/secondaire) ou Département → Filière/Formation → Semestre → UE → EC (supérieur). **Acceptation** : un administrateur d'établissement crée une structure complète des deux types ; un autre établissement ne la voit pas. |
| F-02 | Comptes individuels ou import CSV / Excel | M | Import asynchrone avec rapport ligne par ligne (créé, mis à jour, rejeté + motif), mode simulation (« dry run »), détection des doublons par e-mail/téléphone. **Acceptation** : un fichier de 500 lignes dont 5 erronées produit 495 comptes et un rapport des 5 rejets. |
| F-03 | Identifiant + mot de passe, réinitialisation e-mail ou SMS | M | Jeton de réinitialisation à usage unique, durée courte, haché en base ; même réponse que le compte existe ou non. SMS via un adaptateur de passerelle (AMB-13). **Acceptation** : un jeton utilisé ou expiré est refusé. |
| F-04 | SSO avec l'annuaire (LDAP, CAS, OAuth2) | S | Adaptateurs par établissement ; liaison au compte unique par e-mail vérifié. OIDC/OAuth2 en premier. |
| F-05 | Affecter un enseignant à des classes, disciplines ou UE | M | Entité AffectationEnseignant (enseignant, établissement, année, classe/UE/EC, discipline). Les affectations conditionnent les droits de création et de publication. |

### Module 2 — Création de documents [CDC §4.2]

| Réf. | Exigence (résumé) | Prio. | Interprétation et critère d'acceptation |
|---|---|---|---|
| F-10 | Éditeur : texte riche, tableaux, images, LaTeX, code source | M | Tiptap (contenu stocké en JSON ProseMirror, versionné), KaTeX pour le rendu, blocs de code avec coloration, sauvegarde automatique. **Acceptation** : un document contenant les cinq types d'éléments est exporté en PDF sans perte. Export DOCX/HTML (CDC §3) inclus. |
| F-11 | Bibliothèque de modèles par niveau et par type | M | Modèles administrables sans code : structure (sections pré-remplies), métadonnées imposées, entête. Au moins **un modèle par type listé au CDC §3** (CDC §8.1) — soit 29 types au sens strict du CDC §3, ou 34 avec le découpage plus fin du PM §6 (support de cours ≠ support de présentation, exercices ≠ corrigés, BFEM ≠ Bac, etc.) — voir AMB-18. Le catalogue des modèles est livré au sprint 4. |
| F-12 | Entête institutionnel automatique | M | Bloc d'entête généré à partir du contexte (logo, établissement, année, classe/UE, enseignant), non modifiable manuellement sauf par le modèle. |
| F-13 | Banque de questions réutilisables + tirage aléatoire | S | Types : QCM, vrai/faux, réponse courte, problème. Tirage par critères (chapitre, difficulté, nombre). Graine de tirage enregistrée pour reproductibilité. |
| F-14 | Co-édition par plusieurs auteurs avec commentaires | S | V1 : édition à verrou optimiste + commentaires ancrés. Temps réel (Yjs/Hocuspocus) en option : voir AMB-17. |
| F-15 | Assistant IA de création | C | Couche IA : propositions jamais insérées sans action explicite de l'enseignant. |

### Module 3 — Import et numérisation [CDC §4.3]

| Réf. | Exigence (résumé) | Prio. | Interprétation et critère d'acceptation |
|---|---|---|---|
| F-20 | Téléverser un ou plusieurs fichiers, glisser-déposer, taille max paramétrable | M | Formats CDC §3 : DOCX, ODT, PDF, PPTX, XLSX, images, MP3, MP4, lien externe. Contrôle extension + type MIME réel + taille + antivirus (ClamAV) **avant** mise à disposition. Reprise des envois interrompus (protocole tus ou téléversement multipart S3) [PM]. |
| F-21 | Aperçu en ligne sans téléchargement | M | Conversion asynchrone en PDF (LibreOffice sans interface) et miniatures ; visualisation PDF.js ; lecteurs audio/vidéo. Pour un document confidentiel, aperçu servi en flux avec filigrane, jamais mis en cache. |
| F-22 | OCR des documents scannés ou photographiés | S | Tesseract (fra, eng, ara) en tâche Celery ; texte extrait indexé. |

### Module 4 — Classement, indexation, métadonnées [CDC §4.4, §9.1]

| Réf. | Exigence (résumé) | Prio. | Interprétation et critère d'acceptation |
|---|---|---|---|
| F-30 | Rattacher chaque document à niveau, classe/UE, discipline, chapitre, compétence | M | Rattachements multiples possibles (plusieurs chapitres, compétences). Contrôle de cohérence : le chapitre appartient à la discipline et au niveau choisis. |
| F-31 | Métadonnées obligatoires/facultatives, Dublin Core / LOM | M | 14 champs obligatoires et 3 facultatifs de l'annexe 9.1 ; export Dublin Core (XML/JSON) et LOM. La soumission est bloquée si un champ obligatoire manque. |
| F-32 | Mots-clés libres et taxonomie contrôlée | S | Mots-clés libres + vocabulaire contrôlé administrable par le documentaliste. |

### Module 5 — Recherche et consultation [CDC §4.5]

| Réf. | Exigence (résumé) | Prio. | Interprétation et critère d'acceptation |
|---|---|---|---|
| F-40 | Plein texte dans le contenu et les métadonnées | M | OpenSearch, analyseurs français/anglais/arabe ; filtrage par droits **dans la requête**, pas après. **Acceptation** : un document confidentiel d'un autre établissement n'apparaît ni dans les résultats, ni dans les compteurs de facettes, ni dans les suggestions. |
| F-41 | Filtres niveau, discipline, type, auteur, année, statut | M | Facettes dynamiques ; filtre compétence ajouté par le PM. |
| F-42 | Favoris, historique, recommandations | C | Favoris et historique sont simples : proposés en S anticipé si la capacité le permet [PROP]. Recommandations : couche IA. |

### Module 6 — Versions et validation [CDC §4.6, §5]

| Réf. | Exigence (résumé) | Prio. | Interprétation et critère d'acceptation |
|---|---|---|---|
| F-50 | Historique complet, comparaison, restauration | M | Chaque version est immuable (contenu + empreinte SHA-256). Comparaison textuelle et structurelle ; restaurer crée une **nouvelle** version (l'historique n'est jamais réécrit). |
| F-51 | Circuit de validation paramétrable par type de document | M | Moteur à étapes séquentielles configurable par établissement × type ; 7 statuts ; transitions gardées par des règles. |
| F-52 | Notifications plateforme, e-mail, SMS à chaque changement de statut | S | Le canal plateforme est indispensable dès le M (sinon le valideur n'est pas prévenu) : la notification in-app est livrée avec F-51 [PROP], e-mail/SMS en S. |

### Module 7 — Partage et diffusion [CDC §4.7]

| Réf. | Exigence (résumé) | Prio. | Interprétation et critère d'acceptation |
|---|---|---|---|
| F-60 | Publier pour une classe, un groupe ou une UE, date programmée | M | Publication refusée si le document n'est pas Validé. Programmation exécutée par Celery Beat ; marquage « obligatoire » pour la cible (règle de gratuité RG-19). |
| F-61 | Partager avec des collègues (lecture ou modification) | M | Droit « modification » = co-auteur. Partage limité au périmètre autorisé par la politique de l'établissement. |
| F-62 | Bibliothèque ouverte inter-établissements avec licence | S | Opt-in par document ; licence obligatoire (CC ou interne). |
| F-63 | Intégration LMS (Moodle) et export SCORM | C | Export SCORM 1.2 / IMS CC ; LTI 1.3 comme fournisseur d'outil. |

### Module 8 — Sécurisation des évaluations [CDC §4.8]

| Réf. | Exigence (résumé) | Prio. | Interprétation et critère d'acceptation |
|---|---|---|---|
| F-70 | Espace confidentiel, accès nominatif journalisé | M | Liste nominative d'accès (auteurs + valideurs désignés) ; journal de **chaque** consultation, téléchargement et tentative refusée ; fichiers chiffrés au niveau applicatif [PM]. |
| F-71 | Filigrane nominatif et désactivation du téléchargement avant l'épreuve | S | Filigrane généré à la volée (nom, date, identifiant de consultation). La désactivation du téléchargement réduit le risque mais **n'empêche pas** une capture d'écran [PM §6, module 8]. |
| F-72 | Publication automatique du corrigé après l'épreuve | S | Tâche programmée à la date de fin d'épreuve + délai paramétrable, sous réserve d'autorisation. |

### Module 9 — Archivage, statistiques, tableau de bord [CDC §4.9]

| Réf. | Exigence (résumé) | Prio. | Interprétation et critère d'acceptation |
|---|---|---|---|
| F-80 | Archivage par année, reconduction | M | Clôture d'année : documents Publiés → Archivés (lecture seule). Reconduction : création d'un nouveau document en Brouillon dans l'année cible, lié à l'original (AMB-09). |
| F-81 | Tableau de bord : production par discipline, couverture du programme, en attente de validation | S | Indicateurs calculés en SQL sur MariaDB (vues). Couverture : AMB-06. |
| F-82 | Rapport d'activité exportable PDF, Excel | S | Génération asynchrone. |

### Module 10 — Paiement et téléchargement payant [CDC §4.10]

| Réf. | Exigence (résumé) | Prio. | Interprétation et critère d'acceptation |
|---|---|---|---|
| F-90 | Mode d'accès : gratuit, payant à l'unité, abonnement, pack | S | Le mode « abonnement » dépend de F-93 (C). |
| F-91 | Prix en FCFA par document ou pack, aperçu des premières pages | S | Montants stockés en `DECIMAL(14,2)` avec code devise ISO 4217 (XOF par défaut, paramétrable [PM]) ; pour XOF, qui n'a pas de subdivision usuelle, le service impose des montants entiers. Jamais de nombres flottants. Nombre de pages d'aperçu paramétrable. |
| F-92 | Mobile money (Wave, Orange Money, Free Money) et carte via agrégateur | S | Interface `PaymentProvider` + adaptateurs (PayDunya, PayTech, CinetPay). Moyens réellement disponibles à confirmer par contrat (AMB-08). |
| F-93 | Abonnements mensuels/annuels | C | — |
| F-94 | Codes promotionnels, gratuité pour certains publics | C | — |
| F-95 | Déblocage après confirmation, lien limité en nombre et durée | S | Droit de téléchargement créé **uniquement** par le traitement d'une confirmation vérifiée côté serveur. |
| F-96 | Reçu électronique, historique des achats | S | Reçu PDF numéroté sans rupture de séquence par établissement. |
| F-97 | Filigrane au nom de l'acheteur | S | Mutualisé avec F-71. |
| F-98 | Partage des revenus auteur / établissement / plateforme | C | — |
| F-99 | Tableau de bord financier, export comptable | S | Excel, CSV ; ventes par document, niveau, période ; remboursements. |

### Module 11 — Espace de correction des copies [CDC §4.11]

| Réf. | Exigence (résumé) | Prio. | Interprétation et critère d'acceptation |
|---|---|---|---|
| F-100 | Session de correction rattachée à une évaluation et à son barème | M | Barème structuré en questions/sous-questions avec maximum de points (ou compétences au primaire). |
| F-101 | Collecte : dépôt en ligne (PDF, photo, code) ou numérisation groupée avec découpage | M | Dépôt avec date limite et accusé de réception horodaté. Découpage du PDF groupé par **page de garde à code QR** générée par la plateforme (méthode fiable) ; vérification manuelle du découpage obligatoire [PROP]. |
| F-102 | Anonymisation, levée après délibération | M | Numéro d'anonymat aléatoire non séquentiel ; table de correspondance chiffrée, accessible seulement au rôle autorisé ; levée tracée. |
| F-103 | Annotation : surlignage, commentaires, symboles, stylet, commentaires types | M | Annotations stockées en couche séparée (JSON vectoriel), jamais incrustées dans l'original ; copie annotée générée à la restitution. |
| F-104 | Points par question, calcul automatique | M | Contrainte serveur et base : 0 ≤ points ≤ maximum de la question. |
| F-105 | Correction automatique QCM et réponses courtes | S | Déterministe (pas d'IA) pour QCM ; réponse courte par correspondance normalisée, toujours modifiable. |
| F-106 | Répartition, double correction, arbitrage au-delà d'un seuil | S | Seuil paramétrable par session ; arbitre désigné. |
| F-107 | Suivi de l'avancement et statistiques par question | S | — |
| F-108 | Détection de similitudes entre copies et avec des sources en ligne | S | V1 : entre copies et corpus interne autorisé ; sources en ligne via service externe à choisir (AMB-14). Rapport = indice, jamais preuve. |
| F-109 | Restitution : copie annotée, note, corrigé, à date fixée | M | Publication programmée ; l'apprenant ne voit jamais son numéro d'anonymat associé aux autres. |
| F-110 | Demande de révision dans un délai paramétrable | S | — |
| F-111 | Export Excel/CSV et transmission API à la scolarité / PV | M | Export disponible dès le M ; API sortante documentée (webhook signé + endpoint en lecture). |
| F-112 | IA : suggestion de note et de commentaire, validée par le correcteur | S | Stockée comme PropositionIA ; ne devient jamais une Note sans ValidationHumaine. |
| F-113 | Détection de textes probablement générés par IA | S | Présentée comme indice avec ses limites ; aucune décision automatique. |
| F-114 | Reconnaissance d'écriture manuscrite | S | Tesseract est faible sur le manuscrit : prévoir un adaptateur vers un service HTR spécialisé (AMB-15). |
| F-115 | Retour personnalisé par apprenant, modifiable avant envoi | S | — |
| F-116 | Synthèse des erreurs fréquentes de la classe | S | — |

---

## 2. Exigences non fonctionnelles [CDC §6]

| Réf. | Domaine | Exigence | Mesure / protocole de vérification proposé |
|---|---|---|---|
| ENF-01 | Sécurité | HTTPS, bcrypt/Argon2, 2FA admins et valideurs, journal d'audit des accès confidentiels | Audit OWASP Top 10 (ZAP + revue), tests automatisés de permissions |
| ENF-02 | Protection des données | Loi n° 2008-12, déclaration CDP, consentement parental, hébergement national de préférence | Registre des traitements, procédure de consentement testée ; validation par le DPO/juriste |
| ENF-03 | Performance | Page < 3 s en 3G ; recherche < 2 s sur 100 000 documents | Lighthouse en profil « Slow 3G » sur 5 pages types, médiane de 5 mesures ; k6 sur un jeu de 100 000 documents fictifs, p95 < 2 s |
| ENF-04 | Montée en charge | 10 000 utilisateurs simultanés, extensible horizontalement | Scénario k6 « période d'examens » (consultation + dépôt de copies) ; API sans état |
| ENF-05 | Disponibilité | 99,5 % ; sauvegarde quotidienne, 30 jours, copie hors site | Supervision (Prometheus/Grafana, sondes) ; test de restauration mensuel chronométré |
| ENF-06 | Hors ligne | Android + PWA, consultation et rédaction hors ligne, synchronisation | Tests de synchronisation avec coupure réseau simulée et conflits |
| ENF-07 | Ergonomie | Responsive ; parcours simplifié primaire | Tests utilisateurs en pilote ; mode « simplifié » |
| ENF-08 | Accessibilité | WCAG 2.1 AA | axe-core en CI + audit manuel clavier / lecteur d'écran (NVDA, TalkBack) |
| ENF-09 | Multilinguisme | Interface FR/EN ; contenus langues nationales et arabe (RTL) | i18next ; attribut `lang`/`dir` par document ; polices couvrant les caractères pulaar (ɓ, ɗ, ŋ, ƴ) et wolof |
| ENF-10 | Interopérabilité | OpenAPI, LOM, Dublin Core, SCORM, LTI | Schéma OpenAPI validé en CI |
| ENF-11 | Maintenabilité | Git, ≥ 70 % du code métier couvert, documentation | coverage.py / Vitest en CI, seuil bloquant |
| ENF-12 | Propriété intellectuelle | Auteur et licence sur chaque document ; politique de partage par défaut | Champ licence obligatoire ; mention imprimée dans l'export |
| ENF-13 | Sécurité des paiements | Agrégateur PCI DSS, aucune donnée de carte, vérification serveur, journal, 2FA financier | Tests de rejeu de notification, revue de code |

---

## 3. Exigences ajoutées par le prompt maître (EP)

Ces exigences n'ont pas de référence F- dans le CDC. Elles sont tracées avec le préfixe **EP-** et une priorité **proposée**.

| Réf. | Exigence | Source | Priorité proposée | Justification |
|---|---|---|---|---|
| EP-01 | Architecture multi-tenant avec isolation stricte (API, base, fichiers, recherche, cache, tâches) | PM §4 | M | Condition de F-01 et de RG-02 ; impossible à ajouter après coup |
| EP-02 | Changement de contexte d'établissement sans nouveau compte | PM §4 | M | Découle de la règle « compte unique » du CDC §2 |
| EP-03 | Gestion des années scolaires/universitaires | PM §6 M1 | M | Nécessaire à F-12, F-80 |
| EP-04 | Personnalisation logo, entête, identité visuelle par établissement | PM §4, §11 | M (logo/entête) / S (thème) | Logo requis par F-12 |
| EP-05 | Rattachement apprenants ↔ structures et parents ↔ apprenants, par import ou synchronisation | PM §6 M1 | M | Sans ce rattachement, F-60 ne sait pas qui est la cible |
| EP-06 | Consentements (parents pour mineurs) | PM §5.7, CDC §6 | M | Obligation légale (ENF-02) |
| EP-07 | Exports PDF, DOCX, HTML | CDC §3 (« Formats acceptés ») | M | Explicitement dans le CDC §3, sans numéro F |
| EP-08 | Reprise des téléversements interrompus, analyse de sécurité des fichiers | PM §6 M3 | M | Contexte de faible connectivité ; sécurité |
| EP-09 | Délais de traitement de validation, signature, horodatage | CDC §5 (tableau des statuts) | M | Explicitement dans le CDC §5 |
| EP-10 | Signalement des contenus non conformes | CDC §8.5, PM M7 | S | Parade au risque « droits d'auteur » |
| EP-11 | Liens temporaires sécurisés, traçabilité des accès refusés | PM M8 | M | Condition de F-70 |
| EP-12 | Évaluation par compétences au primaire | CDC §4.11 (règle) | M | Règle de gestion explicite |
| EP-13 | Remboursements traçables, idempotence, montants sans flottants | PM M10 | S (avec le module 10) | Qualité du module 10 |
| EP-14 | Couche IA indépendante des fournisseurs, gouvernance | PM §7 | S | Socle commun de F-15, F-112 à F-116 |
| EP-15 | Analyse pédagogique et remédiation (compétences non maîtrisées, exercices de remédiation) | PM §7.4 | C (sauf F-115, F-116 en S) | Extension au-delà du CDC |
| EP-16 | Mode sombre, personnalisation du thème | PM §11 | S | Confort ; sans impact fonctionnel |
| EP-17 | Effacement des données locales à la déconnexion ; pas de confidentiel hors ligne | PM §13 | M | Condition de sécurité de ENF-06 |
| EP-18 | Supervision, métriques, réplication MariaDB (préparée) | PM §15 | S | Condition de ENF-05 |
| EP-19 | Fichiers PROJECT_STATUS, REQUIREMENTS_TRACEABILITY, CHANGELOG | PM §22 | M (processus) | Continuité du développement |
