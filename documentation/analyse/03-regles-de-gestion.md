# 03 — Règles de gestion essentielles

> Livrable 4. Chaque règle est identifiée (**RG-** pour le CDC, **RP-** pour les règles ajoutées par le prompt maître), rattachée à sa source et associée au **niveau où elle sera garantie**. Une règle critique est garantie à plusieurs niveaux (défense en profondeur).
>
> Niveaux de garantie : **BD** = contrainte MariaDB (CHECK, UNIQUE, FK, déclencheur) · **SVC** = couche service métier Django · **API** = permission DRF · **TÂCHE** = traitement Celery · **UI** = confort uniquement (jamais suffisant seul).

## 1. Droits et organisation

| Réf. | Règle | Source | Garantie |
|---|---|---|---|
| RG-01 | Contrôle d'accès par rôles (RBAC) ; un utilisateur peut cumuler plusieurs rôles | CDC §2 | BD (UNIQUE utilisateur+rôle+établissement+périmètre), SVC |
| RG-02 | Les droits s'appliquent dans le périmètre de rattachement (établissement, département, discipline…) | CDC §2 | SVC (moteur d'autorisation), API, BD (colonne `etablissement_id` obligatoire) |
| RG-03 | Les sujets d'examen et corrigés non publiés ne sont visibles que par leurs auteurs et valideurs désignés | CDC §2 | SVC, API, OpenSearch (non indexés en contenu), MinIO (chiffrés), mobile (jamais hors ligne) |
| RG-04 | Un enseignant affecté dans plusieurs établissements a un compte unique rattaché à chacun | CDC §2 | BD (UNIQUE e-mail ; table d'appartenance) |
| RP-01 | Toutes les permissions sont vérifiées côté serveur ; masquer un bouton n'est pas une protection | PM §5 | API, SVC |
| RP-02 | L'administration technique de la plateforme ne donne pas accès au contenu des sujets confidentiels | PM §5 | SVC (aucune exception « superutilisateur » dans les politiques d'accès confidentielles), chiffrement applicatif, journal |

## 2. Documents, métadonnées, cycle de vie

| Réf. | Règle | Source | Garantie |
|---|---|---|---|
| RG-05 | Chaque type de document dispose de son modèle et de ses métadonnées obligatoires | CDC §3 | BD (FK modèle), SVC |
| RG-06 | Les 14 métadonnées obligatoires de l'annexe 9.1 sont renseignées avant soumission ; statut et version sont automatiques | CDC §9.1 | SVC (garde de transition), BD (NOT NULL pour les colonnes structurelles) |
| RG-07 | **Brouillon** : visible uniquement par l'équipe d'auteurs | CDC §5 | SVC, OpenSearch (ACL auteurs) |
| RG-08 | **Soumis** : contenu figé ; notification au valideur | CDC §5 | BD (version immuable : déclencheur interdisant UPDATE du contenu d'une version non brouillon), SVC |
| RG-09 | **À réviser** : commentaires obligatoires ; délai de traitement paramétrable (ex. 7 jours) | CDC §5 | BD (CHECK commentaire non vide si décision = À réviser/rejet), TÂCHE (relances) |
| RG-10 | **Validé** : signature numérique du valideur et horodatage | CDC §5 | SVC (empreinte SHA-256 de la version + identité 2FA + horodatage serveur), BD |
| RG-11 | **Verrouillé** : sujets d'examen à accès restreint jusqu'à la date de l'épreuve | CDC §5 | SVC, TÂCHE (déverrouillage programmé) |
| RG-12 | **Publié** : visible par les apprenants, parents ou collègues ciblés | CDC §5 | SVC, OpenSearch (ACL cibles) |
| RG-13 | **Archivé** : lecture seule, reconductible l'année suivante | CDC §5 | SVC, BD (déclencheur) |
| RG-14 | Aucun document n'est publié sans validation pédagogique ; le circuit peut être désactivé pour les documents personnels non diffusés | CDC §5 (figure) | SVC (machine à états), BD (CHECK : un document « personnel » ne peut avoir de publication) |
| RG-15 | Un document rejeté revient à l'auteur sans perdre son historique de versions | CDC §5 | BD (versions jamais supprimées : pas de ON DELETE CASCADE) |
| RP-03 | Toute modification d'un document validé produit une nouvelle version et, si nécessaire, une nouvelle validation | PM M6 | SVC |
| RG-16 | Mention de l'auteur et de la licence sur chaque document ; l'établissement définit la politique de partage par défaut | CDC §6 | BD (licence NOT NULL), export |
| RG-17 | Licence obligatoire à la publication ; signalement des contenus | CDC §8.5 | SVC |

## 3. Évaluations et sécurité des sujets

| Réf. | Règle | Source | Garantie |
|---|---|---|---|
| RG-18 | Accès nominatif journalisé à l'espace confidentiel | CDC F-70 | SVC, journal d'audit en ajout seul |
| RP-04 | Les sujets non publiés n'apparaissent jamais dans la recherche publique, les caches hors ligne, les aperçus non autorisés ou les espaces publics de stockage | PM M8 | OpenSearch, Service Worker (liste d'exclusion), MinIO (bucket privé, URL présignées courtes) |
| RP-05 | Les tentatives d'accès non autorisées sont tracées | PM M8 | SVC → EvenementSecurite |

## 4. Paiement [CDC §4.10]

| Réf. | Règle | Source | Garantie |
|---|---|---|---|
| RG-19 | Les documents obligatoires pour les inscrits restent gratuits dans leur classe ou UE | CDC §4.10 | SVC (calcul du droit d'accès avant le prix) |
| RG-20 | Seuls l'administrateur d'établissement et le gestionnaire financier fixent les prix et consultent les recettes | CDC §4.10 | API, SVC |
| RG-21 | L'auteur doit consentir à la vente de son document | CDC §4.10 | BD (consentement horodaté requis pour un tarif actif), SVC |
| RG-22 | Les sujets non encore passés et corrigés confidentiels ne peuvent jamais être mis en vente | CDC §4.10 | SVC, BD (déclencheur sur `tarif`) |
| RG-23 | Confirmation vérifiée côté serveur avant tout déblocage ; échec ou attente = aucun accès | CDC §4.10 | SVC, BD (droit de téléchargement lié à une transaction au statut « confirmée ») |
| RG-24 | Procédure de remboursement (fichier défectueux, double débit) | CDC §4.10 | SVC, journal |
| RG-25 | Aucune donnée de carte stockée | CDC §4.10 | Architecture (saisie chez l'agrégateur) |
| RG-26 | Journalisation de toutes les transactions (montant, moyen, référence, statut, date) | CDC §4.10 | BD |
| RG-27 | Tarification et facturation conformes à la fiscalité (TVA éventuelle) | CDC §4.10 | À valider avec le service comptable (AMB-10) |
| RG-28 | Lien de téléchargement valable un nombre de fois et une durée paramétrables ; aperçu gratuit des premières pages | CDC F-91, F-95 | BD (compteurs, CHECK), SVC |
| RP-06 | Notifications des prestataires authentifiées ; traitements idempotents ; montants en DECIMAL | PM M10 | BD (UNIQUE fournisseur + référence externe), SVC |
| RP-07 | Aucun paiement simulé en production | PM M10 | Configuration (adaptateur « sandbox » interdit si `ENV=production`) |

## 5. Correction des copies [CDC §4.11]

| Réf. | Règle | Source | Garantie |
|---|---|---|---|
| RG-29 | Seuls les correcteurs désignés accèdent aux copies de leur session ; consultations et modifications de notes journalisées | CDC §4.11 | API, SVC, BD (historique des notes) |
| RG-30 | Note verrouillée après délibération ; modification ultérieure avec l'accord du président du jury ou du chef d'établissement | CDC §4.11 | BD (déclencheur), SVC (workflow d'autorisation) |
| RG-31 | Au primaire, correction possible par compétences (acquis, en cours, non acquis) | CDC §4.11 | BD (ENUM), SVC |
| RG-32 | Conservation des copies pendant la durée légale, puis archivage ou suppression | CDC §4.11 | TÂCHE (purge programmée, paramètre par établissement) |
| RG-33 | L'IA ne fixe jamais une note seule ; toute proposition est relue et validée, avec trace | CDC §4.11 | BD (une note issue de l'IA exige une ValidationHumaine), SVC |
| RG-34 | Similitude ou indice IA : aucune sanction automatique ; l'apprenant peut s'expliquer | CDC §4.11 | SVC (aucune action automatique câblée) |
| RG-35 | Copies anonymisées avant envoi à un service d'IA ou anti-plagiat ; pas d'entraînement de modèles tiers | CDC §4.11 | SVC (pipeline d'anonymisation), contrat fournisseur |
| RG-36 | Anonymat pendant la correction, levée après délibération | CDC F-102 | SVC, BD (table de correspondance séparée et chiffrée) |
| RG-37 | Arbitrage si l'écart dépasse un seuil paramétrable | CDC F-106 | SVC |
| RG-38 | Demande de révision dans un délai paramétrable | CDC F-110 | SVC, BD |
| RG-39 | Restitution à la date fixée par l'enseignant | CDC F-109 | TÂCHE |
| RP-08 | Les points attribués ne dépassent pas le maximum du barème | PM M11 | **BD (CHECK + déclencheur)**, SVC, UI |
| RP-09 | Copie originale conservée séparément de la copie annotée ; annotations stockées indépendamment | PM M11 | Stockage (objets distincts, original en lecture seule) |

## 6. Données personnelles et hors ligne

| Réf. | Règle | Source | Garantie |
|---|---|---|---|
| RG-40 | Double authentification pour administrateurs, valideurs et gestionnaire financier | CDC §6 | SVC (accès refusé tant que la 2FA n'est pas activée) |
| RG-41 | Consentement des parents pour les mineurs | CDC §6 | BD (Consentement), SVC |
| RP-10 | Documents confidentiels jamais stockés hors ligne par défaut ; droits réévalués à la synchronisation ; données locales effacées à la déconnexion si nécessaire | PM §13 | Mobile/PWA, API de synchronisation |
| RP-11 | Résultats d'IA jamais fictifs ; services indisponibles signalés | PM §7.5 | SVC (statut explicite « service non configuré ») |
