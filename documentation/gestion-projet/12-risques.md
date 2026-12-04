# 12 — Risques techniques et fonctionnels

> Livrable 16. Reprend les cinq risques du CDC §8.5 et ajoute les risques identifiés pendant l'analyse. Probabilité (P) et impact (I) notés de 1 à 3 ; criticité = P × I.

| ID | Risque | Source | P | I | Crit. | Parade |
|---|---|---|---|---|---|---|
| R-01 | Faible adoption par les enseignants | CDC | 2 | 3 | 6 | Ateliers avec enseignants des 4 niveaux dès le sprint 0 ; parcours simplifié pour le primaire ; référents formés par établissement ; mesure de satisfaction au pilote |
| R-02 | Connectivité et équipement insuffisants | CDC | 3 | 2 | 6 | PWA légère, budget de performance (< 3 s en 3G) vérifié en CI, consultation hors ligne, téléversements résumables, compression |
| R-03 | **Fuite de sujets d'examen** | CDC | 2 | 3 | 6 | Chiffrement applicatif, accès nominatif, aucune indexation de contenu, jamais hors ligne, filigrane, journal d'audit chaîné, 2FA, alertes ; rappel : aucune mesure n'empêche une capture d'écran |
| R-04 | Dépendance à un prestataire | CDC | 2 | 2 | 4 | Code et données propriété du maître d'ouvrage, technologies libres, interfaces d'adaptateurs (S3, paiement, SMS, IA), documentation |
| R-05 | Non-respect des droits d'auteur | CDC | 2 | 2 | 4 | Licence obligatoire, signalement, consentement à la vente |
| R-06 | **Stockage objet : MinIO communautaire n'est plus maintenu** | Analyse | 3 | 3 | 9 | Code S3 pur ; choix d'une solution maintenue (D-02) ; chiffrement applicatif indépendant du serveur |
| R-07 | Fuite de données entre établissements (requête non filtrée) | Analyse | 2 | 3 | 6 | Cinq barrières (architecture/05), tests d'isolation générés pour chaque endpoint, FK composites |
| R-08 | Périmètre total supérieur à l'enveloppe de 14 semaines | Analyse | 3 | 2 | 6 | Arbitrage D-04 ; ordre strict M → S → C ; jalon J3 |
| R-09 | Agrégateur de paiement : délais contractuels, moyens indisponibles, notifications non fiables | Analyse | 2 | 2 | 4 | Contractualisation anticipée ; rapprochement périodique ; adaptateurs multiples ; module S décalable sans toucher aux M |
| R-10 | Qualité du découpage automatique des copies papier | Analyse | 2 | 2 | 4 | Pages de garde à code QR ; vérification manuelle obligatoire ; prototype au sprint 9 avec de vraies copies fictives numérisées |
| R-11 | Qualité de l'IA (manuscrit, langues nationales) et coût | Analyse | 3 | 2 | 6 | IA facultative, toujours validée par un humain ; limites affichées ; statut explicite si indisponible ; budget de traitement par établissement |
| R-12 | Conformité loi 2008-12 / CDP, données de mineurs, transferts hors du Sénégal | Analyse | 2 | 3 | 6 | Registre des traitements, consentements horodatés, minimisation, anonymisation avant tout service externe, validation juridique avant le pilote |
| R-13 | Fidélité des exports PDF/DOCX (formules, RTL, polices des langues nationales) | Analyse | 2 | 2 | 4 | Rendu PDF côté serveur depuis le même HTML ; polices embarquées couvrant l'arabe et les caractères pulaar/wolof ; tests de rendu visuel |
| R-14 | Performance de la recherche sur 100 000 documents avec filtrage par droits | Analyse | 2 | 2 | 4 | ACL dénormalisées dans l'index, filtres `terms` ; jeu de test de 100 000 documents fictifs dès le sprint 7 |
| R-15 | Conflits de synchronisation hors ligne | Analyse | 2 | 2 | 4 | Hors ligne limité aux brouillons et à la consultation ; version de base + détection de conflit, jamais d'écrasement silencieux |
| R-16 | Évolution de Django / MariaDB pendant le projet | Analyse | 2 | 1 | 2 | Versions LTS (D-01) ; dépendances verrouillées ; montée de version planifiée pendant la maintenance |
| R-17 | Données de test réalistes contenant des données personnelles réelles | Analyse | 1 | 3 | 3 | Données exclusivement fictives générées (PM §18) ; interdiction d'importer des données réelles hors production |
