# 10 — Backlog produit priorisé

> Livrable 14. Organisation : **épopées** (une par module + socle), **récits utilisateur** rattachés aux exigences. Ordre de priorité : (1) socle et sécurité, (2) exigences **M** dans l'ordre de dépendance, (3) exigences **S**, (4) exigences **C**. Estimation en points (suite de Fibonacci) indicative, à affiner en réunion de planification.
>
> Définition de « terminé » (commune à tous les récits) : code revu ; tests unitaires et d'API ; tests de permissions et d'isolation pour tout endpoint ; schéma OpenAPI à jour ; textes FR/EN ; contrôle axe-core sans erreur ; traçabilité mise à jour ; démontré sur l'environnement de recette avec MariaDB.

## Épopée E0 — Socle technique et sécurité (EP-01, EP-02, ENF-01, ENF-05, ENF-11)

| ID | Récit | Réf. | Prio. | Pts |
|---|---|---|---|---|
| E0-01 | En tant qu'équipe, je dispose d'un dépôt, d'un Docker Compose (MariaDB, Redis, stockage S3, OpenSearch, ClamAV, Mailpit) et d'une CI qui lance les tests sur MariaDB | ENF-11 | M | 8 |
| E0-02 | En tant qu'équipe, toutes les tables locales héritent de `TenantScopedModel` et toute requête sans contexte échoue | EP-01 | M | 8 |
| E0-03 | En tant qu'équipe, un moteur d'autorisation unique `authz.check` est appelé par toutes les vues | RP-01 | M | 13 |
| E0-04 | En tant qu'équipe, chaque action sensible écrit dans un journal d'audit chaîné, en ajout seul | RG-18 | M | 5 |
| E0-05 | En tant qu'équipe, l'outbox transactionnelle alimente les projections (index, notifications) | §6.2 archi. | M | 8 |
| E0-06 | En tant qu'exploitant, je sauvegarde chaque jour MariaDB et le stockage objet, et un test de restauration automatisé vérifie le résultat | ENF-05 | M | 8 |
| E0-07 | En tant qu'utilisateur, l'interface s'affiche en français ou en anglais, en mode clair ou sombre, avec la coque (menu, sélecteurs, recherche, notifications) | ENF-09, EP-16 | M | 8 |

## Épopée E1 — Utilisateurs et structures (M1)

| ID | Récit | Réf. | Prio. | Pts |
|---|---|---|---|---|
| E1-01 | En tant qu'utilisateur, je me connecte avec identifiant et mot de passe, et la double authentification m'est imposée si mon profil l'exige | F-03, RG-40 | M | 8 |
| E1-02 | En tant qu'utilisateur, je réinitialise mon mot de passe par e-mail (SMS dès que la passerelle est contractée) | F-03 | M | 5 |
| E1-03 | En tant qu'utilisateur multi-établissements, je change d'établissement actif sans me reconnecter | EP-02 | M | 3 |
| E1-04 | En tant qu'administrateur plateforme, je crée un établissement et son premier administrateur | F-01 | M | 5 |
| E1-05 | En tant qu'AE, je crée les années, cycles, niveaux, classes, séries, groupes | F-01, EP-03 | M | 8 |
| E1-06 | En tant qu'AE du supérieur, je crée départements, filières, formations, semestres, UE, EC et crédits | F-01 | M | 8 |
| E1-07 | En tant qu'AE, je crée un compte ou j'importe des comptes depuis CSV/Excel avec un rapport d'erreurs | F-02 | M | 8 |
| E1-08 | En tant qu'AE, j'attribue des rôles dans un périmètre et j'affecte les enseignants | F-05, RG-01 | M | 8 |
| E1-09 | En tant qu'AE, je rattache apprenants et parents (saisie ou import) | EP-05 | M | 5 |
| E1-10 | En tant que parent, je donne ou retire un consentement pour mon enfant mineur | EP-06, RG-41 | M | 5 |
| E1-11 | En tant qu'administrateur plateforme, je charge les référentiels sénégalais (cycles, niveaux, disciplines, BFEM/Bac, LMD) | F-01 | M | 5 |
| E1-12 | En tant qu'utilisateur, je me connecte par l'annuaire de mon établissement (OIDC, puis CAS/LDAP) | F-04 | S | 8 |

## Épopée E2 — Documents, métadonnées, import (M2, M3, M4)

| ID | Récit | Réf. | Prio. | Pts |
|---|---|---|---|---|
| E2-01 | En tant qu'enseignant, je crée un document en choisissant son type et ses rattachements, et les métadonnées obligatoires me sont demandées | F-30, F-31 | M | 8 |
| E2-02 | En tant qu'enseignant, je téléverse un ou plusieurs fichiers par glisser-déposer, avec reprise après coupure, et je suis averti si un fichier est refusé | F-20, EP-08 | M | 13 |
| E2-03 | En tant qu'utilisateur autorisé, je prévisualise un fichier sans le télécharger | F-21 | M | 8 |
| E2-04 | En tant qu'enseignant, je rédige dans l'éditeur (texte riche, tableaux, images, LaTeX, code) avec sauvegarde automatique | F-10 | M | 13 |
| E2-05 | En tant qu'enseignant, je pars d'un modèle de ma bibliothèque et l'entête institutionnel est généré | F-11, F-12 | M | 8 |
| E2-06 | En tant qu'AE, j'administre les modèles sans développement | F-11 | M | 8 |
| E2-07 | En tant qu'enseignant, j'exporte en PDF, DOCX, HTML | EP-07 | M | 8 |
| E2-08 | En tant que documentaliste, j'exporte les métadonnées en Dublin Core et LOM | F-31 | M | 3 |
| E2-09 | En tant qu'équipe, la bibliothèque initiale contient au moins un modèle par type du CDC §3 | F-11, CDC §8.1 | M | 13 |
| E2-10 | En tant qu'enseignant, l'OCR rend mes documents scannés recherchables | F-22 | S | 5 |
| E2-11 | En tant que documentaliste, je gère une taxonomie contrôlée | F-32 | S | 5 |
| E2-12 | En tant qu'enseignant, je gère une banque de questions et je génère un sujet par tirage | F-13 | S | 13 |
| E2-13 | En tant que co-auteur, je modifie et commente un document partagé | F-14 | S | 8 |

## Épopée E3 — Versions, validation, diffusion, recherche (M5, M6, M7)

| ID | Récit | Réf. | Prio. | Pts |
|---|---|---|---|---|
| E3-01 | En tant qu'auteur, je consulte, compare et restaure les versions | F-50 | M | 8 |
| E3-02 | En tant qu'AE, je configure un circuit à étapes par type de document | F-51 | M | 8 |
| E3-03 | En tant qu'auteur, je soumets ; la version est figée et le valideur notifié dans la plateforme | F-51, RG-08 | M | 8 |
| E3-04 | En tant que valideur, je valide (signé, 2FA), demande une révision ou rejette avec commentaire | F-51, RG-09, RG-10 | M | 8 |
| E3-05 | En tant qu'auteur, je publie un document validé pour une classe, un groupe ou une UE, maintenant ou à une date | F-60 | M | 8 |
| E3-06 | En tant qu'auteur, je partage avec un collègue en lecture ou en modification | F-61 | M | 5 |
| E3-07 | En tant qu'utilisateur, je recherche en plein texte et je filtre, sans jamais voir ce que je n'ai pas le droit de voir | F-40, F-41 | M | 13 |
| E3-08 | En tant qu'apprenant, je consulte hors ligne les documents publiés pour ma classe (PWA) | ENF-06 | M | 8 |
| E3-09 | En tant qu'utilisateur, je reçois les notifications par e-mail et SMS | F-52 | S | 5 |
| E3-10 | En tant qu'auteur, je propose un document à la bibliothèque ouverte avec une licence | F-62 | S | 8 |
| E3-11 | En tant qu'utilisateur, je signale un contenu non conforme | EP-10 | S | 3 |

## Épopée E4 — Sécurisation des évaluations, archivage (M8, M9)

| ID | Récit | Réf. | Prio. | Pts |
|---|---|---|---|---|
| E4-01 | En tant qu'auteur, je dépose un sujet dans l'espace confidentiel : il est chiffré, accessible aux seules personnes désignées, chaque accès est journalisé | F-70 | M | 13 |
| E4-02 | En tant qu'AE, je suis alerté de toute tentative d'accès refusée à un sujet | RP-05 | M | 3 |
| E4-03 | En tant qu'équipe, un sujet verrouillé est publié automatiquement après la date d'épreuve si l'autorisation est configurée | RG-11 | M | 5 |
| E4-04 | En tant qu'AE ou documentaliste, je clôture l'année : les documents passent en archive, lecture seule | F-80 | M | 8 |
| E4-05 | En tant qu'enseignant, je reconduis un document dans l'année suivante | F-80 | M | 5 |
| E4-06 | En tant qu'auteur, je consulte un sujet avec filigrane nominatif, téléchargement désactivé | F-71 | S | 5 |
| E4-07 | En tant qu'enseignant, le corrigé est publié automatiquement après l'épreuve | F-72 | S | 3 |
| E4-08 | En tant qu'AE ou valideur, je consulte le tableau de bord pédagogique (production, couverture, attente) | F-81 | S | 8 |
| E4-09 | En tant qu'AE, j'exporte un rapport d'activité PDF / Excel | F-82 | S | 5 |

## Épopée E5 — Correction des copies (M11)

| ID | Récit | Réf. | Prio. | Pts |
|---|---|---|---|---|
| E5-01 | En tant qu'enseignant, je crée une session liée à une évaluation et à son barème (questions, sous-questions ou compétences) | F-100, RG-31 | M | 8 |
| E5-02 | En tant qu'apprenant, je dépose ma copie (PDF, photos, code) et je reçois un accusé de réception | F-101 | M | 8 |
| E5-03 | En tant qu'enseignant, j'importe un lot numérisé, découpé automatiquement par code QR, et je vérifie le découpage | F-101 | M | 13 |
| E5-04 | En tant qu'enseignant, les copies sont anonymisées et l'anonymat n'est levé qu'après délibération | F-102 | M | 8 |
| E5-05 | En tant que correcteur, j'annote à l'écran (surlignage, commentaires, symboles, stylet, commentaires types) | F-103 | M | 13 |
| E5-06 | En tant que correcteur, je saisis les points par question ; la note est calculée et ne peut dépasser le barème | F-104, RP-08 | M | 8 |
| E5-07 | En tant qu'enseignant, je restitue copies annotées, notes et corrigé à une date fixée | F-109 | M | 8 |
| E5-08 | En tant qu'enseignant, j'exporte les notes (Excel, CSV) et je les transmets par API | F-111 | M | 8 |
| E5-09 | En tant qu'enseignant, les notes sont verrouillées après délibération ; une modification exige une autorisation formelle | RG-30 | M | 5 |
| E5-10 | Correction automatique QCM / réponses courtes | F-105 | S | 5 |
| E5-11 | Répartition, double correction, arbitrage | F-106 | S | 8 |
| E5-12 | Suivi de l'avancement et statistiques par question | F-107 | S | 5 |
| E5-13 | Demande de révision de note | F-110 | S | 5 |

## Épopée E6 — Commercialisation (M10)

| ID | Récit | Réf. | Prio. | Pts |
|---|---|---|---|---|
| E6-01 | En tant qu'auteur, je consens à la vente de mon document | RG-21 | S | 3 |
| E6-02 | En tant que gestionnaire financier, je définis mode d'accès, prix et packs | F-90, F-91 | S | 8 |
| E6-03 | En tant qu'acheteur, je consulte l'aperçu, je commande et je paie par mobile money ou carte via l'agrégateur | F-92 | S | 13 |
| E6-04 | En tant qu'équipe, une notification de paiement est authentifiée, revérifiée et traitée une seule fois | RP-06 | S | 8 |
| E6-05 | En tant qu'acheteur, je télécharge un PDF filigrané, dans la limite du nombre et de la durée | F-95, F-97 | S | 8 |
| E6-06 | En tant qu'acheteur, je reçois un reçu et je consulte mes achats | F-96 | S | 5 |
| E6-07 | En tant que gestionnaire financier, je traite un remboursement | RG-24 | S | 5 |
| E6-08 | En tant que gestionnaire financier, je suis les ventes et j'exporte la comptabilité | F-99 | S | 8 |
| E6-09 | Abonnements | F-93 | C | 13 |
| E6-10 | Codes promotionnels et gratuités | F-94 | C | 8 |
| E6-11 | Partage des revenus | F-98 | C | 8 |

## Épopée E7 — Intelligence artificielle

| ID | Récit | Réf. | Prio. | Pts |
|---|---|---|---|---|
| E7-01 | En tant qu'AE, j'autorise des fournisseurs d'IA et je fixe la politique de transfert de données | EP-14 | S | 8 |
| E7-02 | En tant que correcteur, j'obtiens une suggestion de note et de commentaire que j'accepte, modifie ou rejette | F-112 | S | 13 |
| E7-03 | En tant que correcteur, je génère un retour personnalisé modifiable avant envoi | F-115 | S | 8 |
| E7-04 | En tant qu'enseignant, j'obtiens une synthèse des erreurs fréquentes de la classe | F-116 | S | 8 |
| E7-05 | En tant qu'enseignant, j'obtiens un rapport de similitude entre copies et sources autorisées | F-108 | S | 13 |
| E7-06 | En tant qu'enseignant, j'obtiens un indice de texte généré par IA, présenté comme un indice | F-113 | S | 5 |
| E7-07 | En tant que correcteur, je dispose d'une transcription des copies manuscrites | F-114 | S | 8 |
| E7-08 | Assistant IA de création | F-15 | C | 13 |
| E7-09 | Favoris, historique, recommandations | F-42 | C | 8 |

## Épopée E8 — Mobilité, interopérabilité, mise en production

| ID | Récit | Réf. | Prio. | Pts |
|---|---|---|---|---|
| E8-01 | Application Flutter Android : connexion, consultation hors ligne, dépôt de copie, notifications | ENF-06 | M (consultation) / S | 21 |
| E8-02 | Rédaction hors ligne et résolution des conflits | ENF-06 | S | 13 |
| E8-03 | Export SCORM et LTI 1.3 | F-63 | C | 13 |
| E8-04 | Tests de charge, audit de sécurité OWASP, recette, pilote 4 établissements | CDC §8.4 | M | 21 |
