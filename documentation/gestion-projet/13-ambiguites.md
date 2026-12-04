# 13 — Décisions structurantes et ambiguïtés à valider

> Livrable 17. Partie 1 : les **décisions** qui conditionnent le démarrage du socle technique (PM §25 : « attends ma validation des choix structurants »). Partie 2 : les **ambiguïtés** du CDC et du PM, chacune avec une proposition par défaut ; elles peuvent être tranchées au fil des sprints, avant le sprint indiqué.

## Partie 1 — Décisions à arbitrer avant le sprint 1

| ID | Décision | Proposition | Alternatives | Impact si différé |
|---|---|---|---|---|
| **D-01** | Versions de la pile | **MariaDB 11.8 LTS** (maintenue jusqu'en juin 2028) + **Django 5.2 LTS** (correctifs de sécurité jusqu'en avril 2028) + Python 3.12 | MariaDB 12.3 LTS (mai 2026, support plus long, moins de recul) ; Django 6.x (non LTS) | Bloquant pour le sprint 1 |
| **D-02** | Stockage objet | Code **S3 pur** ; serveur de production à choisir parmi Garage, SeaweedFS ou le S3 d'un hébergeur national ; MinIO communautaire seulement en développement, s'il est conservé | Conserver MinIO (édition communautaire archivée en février 2026, plus de correctifs ; ou offre AIStor sous licence de l'éditeur) | Le PM impose MinIO : un écart au PM doit être approuvé |
| **D-03** | Multi-tenant | Base et schéma partagés, `etablissement_id` + FK composites + 5 barrières (architecture/05) | Une base par établissement | Bloquant : structure tout le modèle |
| **D-04** | Capacité et planning | Option A (6 développeurs, M en 7 sprints) ou B (4 développeurs, M en 10 sprints) | Option C (repousser la numérisation groupée) : déconseillée | Conditionne le calendrier |
| **D-05** | Paiement | Module 10 (toutes exigences S) après les M, sprints 14–15 ; **choisir un agrégateur** et obtenir des identifiants sandbox avant le sprint 13 | Développer en parallèle si un agrégateur est déjà contractualisé | Sans identifiants, seuls les adaptateurs et tests sandbox sont possibles ; aucun paiement simulé en production |
| **D-06** | Hébergement et passerelles | Hébergement national ou institutionnel ; passerelle SMS sénégalaise ; serveur SMTP institutionnel | Hébergement cloud international (à justifier au regard de la loi 2008-12 et de la CDP) | Conditionne F-03 (SMS), F-52, F-96 et la déclaration CDP |
| **D-07** | Fournisseurs d'IA | Par défaut **aucun** service IA actif ; l'établissement autorise explicitement chaque fournisseur ; privilégier un modèle open source auto-hébergé pour les copies d'apprenants | API d'un fournisseur étranger avec engagement contractuel de non-entraînement | Conditionne F-112 à F-116 (sprints 16–17) |
| **D-08** | Diagrammes | **Mermaid** (rendu natif dans GitHub, validé automatiquement) | PlantUML (rendu GitHub non natif) | Aucun : le PM accepte les deux |

## Partie 2 — Ambiguïtés

| ID | Sujet | Constat | Proposition par défaut | À trancher avant |
|---|---|---|---|---|
| AMB-01 | Saisie des notes : hors périmètre ou non ? | Le CDC §1.4 exclut « la saisie des notes » de la V1, mais F-104 (M) exige la « saisie des points question par question » et F-111 (M) l'export des notes | La plateforme saisit les **points de correction** d'une session et calcule la note de la copie ; elle ne gère **ni** bulletins, **ni** moyennes, **ni** délibérations, qui restent dans le logiciel de scolarité (PM M11 va dans ce sens) | Sprint 9 |
| AMB-02 | Président du jury, correcteur, arbitre | Ces rôles apparaissent dans les règles (CDC §4.11) mais pas parmi les 9 profils | **Rôles contextuels** attribués sur une session (pas de 10e profil) ; le président du jury est désigné par l'AE | Sprint 9 |
| AMB-03 | Délibération | La note est « verrouillée après la délibération », mais la délibération est hors plateforme | L'AE ou le président du jury enregistre la date de délibération (ou la scolarité la transmet par API) ; cet enregistrement verrouille les notes | Sprint 10 |
| AMB-04 | Documents d'un vacataire entre établissements | Un enseignant affecté à deux établissements veut réutiliser ses cours | Un document appartient à l'établissement où il a été créé ; réutilisation par la bibliothèque ouverte ou par une copie explicite autorisée par les deux politiques | Sprint 7 |
| AMB-05 | Circuit à plusieurs niveaux | Le CDC cite plusieurs valideurs possibles (inspecteur, conseiller, comité) sans dire s'ils se succèdent | Circuit à **étapes séquentielles** configurables ; chaque étape exige « un » ou « tous » les valideurs désignés | Sprint 6 |
| AMB-06 | Taux de couverture du programme (F-81) | Non défini | Part des chapitres du référentiel (par discipline et niveau) ayant au moins un document validé ou publié dans l'année | Sprint 13 |
| AMB-07 | Hébergement national | « De préférence » national | Voir D-06 | Sprint 18 |
| AMB-08 | Moyens de paiement réellement disponibles | Wave, Orange Money, Free Money et carte ne sont pas forcément tous proposés par un même agrégateur | Vérifier l'offre et les tarifs de PayDunya, PayTech, CinetPay au moment du choix ; plusieurs adaptateurs possibles | Sprint 13 |
| AMB-09 | Reconduction (F-80) | Un document reconduit garde-t-il sa validation ? | Nouveau document en Brouillon dans l'année N+1 ; circuit **allégé** (une étape) paramétrable, sauf pour les sujets d'examen (circuit complet) | Sprint 8 |
| AMB-10 | Fiscalité | TVA « éventuelle », à vérifier (CDC §4.10) | Champ taux de taxe par tarif, désactivé par défaut ; validation par le service comptable | Sprint 14 |
| AMB-11 | Achat par un apprenant mineur | Non traité | Un apprenant mineur ne paie pas lui-même : l'achat est fait par un parent rattaché (bénéficiaire = l'enfant) ; paramétrable par établissement | Sprint 14 |
| AMB-12 | Accès des parents aux résultats | Le CDC limite le parent aux « documents publiés pour l'enfant » ; le PM ajoute les « informations pédagogiques autorisées » | Par défaut, le parent voit les documents ; l'accès aux notes et copies corrigées est une option de l'établissement | Sprint 10 |
| AMB-13 | Passerelle SMS | Réinitialisation (F-03), notifications (F-52) et reçus (F-96) par SMS : aucun prestataire désigné | Adaptateur `SmsGateway` ; e-mail seul tant qu'aucun contrat n'existe, signalé clairement | Sprint 2 (e-mail), Sprint 11 (SMS) |
| AMB-14 | Plagiat avec « sources en ligne » (F-108) | Nécessite un service externe (coût, transfert de données) | V1 : comparaison entre copies et corpus interne autorisé ; sources en ligne via un fournisseur à choisir, avec copies anonymisées | Sprint 17 |
| AMB-15 | Lecture des copies manuscrites (F-114) | Tesseract reconnaît mal l'écriture manuscrite | Adaptateur vers un service HTR spécialisé ; résultat toujours présenté comme une aide, avec indice de confiance | Sprint 17 |
| AMB-16 | Heure de dépôt d'une copie faite hors ligne | L'heure locale de l'appareil n'est pas fiable | L'heure de réception serveur fait foi ; l'heure déclarée est conservée à titre indicatif ; tolérance paramétrable | Sprint 9 |
| AMB-17 | Co-édition (F-14) | « Co-édition par plusieurs auteurs » : simultanée ou non ? | V1 : verrou optimiste + commentaires ; co-édition simultanée (Yjs) en option si le besoin est confirmé par le pilote | Sprint 12 |
| AMB-18 | Nombre de modèles initiaux | « Au moins un par type listé en section 3 » : 29 types au sens strict, 34 avec le découpage du PM | 34 modèles (découpage fin), à rédiger avec des enseignants référents des 4 niveaux | Sprint 4 |
| AMB-19 | Signature numérique du valideur | Niveau non précisé (CDC §5) | Signature électronique simple : empreinte SHA-256 de la version + identité authentifiée par 2FA + horodatage serveur, conservées et vérifiables. Une signature qualifiée (certificat, PKI) relèverait d'un cadre juridique à confirmer par le juriste | Sprint 6 |
| AMB-20 | Durée légale de conservation des copies | « Fixée par l'institution » | Paramètre par établissement, **sans valeur par défaut** : la purge ne s'active pas tant qu'il n'est pas renseigné | Sprint 10 |
| AMB-21 | Profil « co-auteur » | Profil global dans le CDC, mais les droits sont par document | Droit contextuel par document (voir matrice §1) ; profil conservé pour les intervenants externes | Sprint 2 |
| AMB-22 | Découpage automatique des copies papier | Méthode non précisée | Pages de garde à code QR générées par la plateforme et imprimées avant l'épreuve ; sans elles, découpage par nombre de pages fixe + vérification manuelle | Sprint 9 |
