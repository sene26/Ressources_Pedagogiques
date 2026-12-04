# 11 — Plan de développement par sprints

> Livrable 15. Sprints de deux semaines (CDC §8, PM §19). Hypothèse d'équipe : **4 développeurs** (2 back-end, 1 front-end, 1 full stack/mobile), 1 responsable produit, 1 testeur à mi-temps, appui ponctuel UX et DevOps. Vélocité initiale supposée : ≈ 40 points par sprint, à recalibrer après le sprint 2.

## 1. Écart avec le planning du cahier des charges

Le CDC §8.2 prévoit **14 semaines** de développement pour les modules M (7 sprints). Notre estimation des 26 exigences M **et** du socle de sécurité qu'elles supposent (multi-tenant, autorisation, chiffrement, audit, sauvegardes) est de **10 sprints (20 semaines)** avec l'équipe ci-dessus. Trois options :

| Option | Effet |
|---|---|
| A. Renforcer l'équipe (6 développeurs, deux pistes parallèles « documentaire » et « évaluation ») | M en 7 sprints, conforme au CDC |
| B. Conserver l'équipe et allonger la phase 3 de 6 semaines | Livraison des M décalée d'environ 1,5 mois |
| C. Conserver l'équipe et la durée, et repousser la numérisation groupée (F-101, volet papier) en V1.1 | Contraire au CDC (F-101 est M) : déconseillé |

**Recommandation : option A ou B** — à arbitrer (décision D-04).

## 2. Calendrier proposé (option B, équipe de 4)

| Sprint | Semaines | Objectif | Contenu (récits du backlog) | Exigences |
|---|---|---|---|---|
| **0** | 1–2 | Validation de la conception | Revue de ce dossier, arbitrage des décisions D-01 à D-08, maquettes validées avec des enseignants des 4 niveaux | — |
| **1** | 3–4 | Socle exécutable | E0-01, E0-02, E0-04, E0-07 ; exécution du modèle physique sur MariaDB 11.8 ; premiers tests d'isolation | EP-01, ENF-09, ENF-11 |
| **2** | 5–6 | Identité et autorisation | E1-01, E1-02, E1-03, E0-03, E1-07 (création unitaire) | F-02, F-03, EP-02, RG-40 |
| **3** | 7–8 | Structures pédagogiques | E1-04 à E1-11, E0-06 | F-01, F-02 (import), F-05, EP-03, EP-05, EP-06 |
| **4** | 9–10 | Documents et fichiers | E2-01, E2-02, E2-03, E2-08, E0-05 | F-20, F-21, F-30, F-31, EP-08 |
| **5** | 11–12 | Éditeur et modèles | E2-04, E2-05, E2-06, E2-07, début E2-09 | F-10, F-11, F-12, EP-07 |
| **6** | 13–14 | Versions et validation | E3-01 à E3-04 (notifications in-app incluses), suite E2-09 | F-50, F-51, F-52 (partiel), EP-09 |
| **7** | 15–16 | Diffusion et recherche | E3-05 à E3-08 | F-40, F-41, F-60, F-61, ENF-06 (PWA) |
| **8** | 17–18 | Sécurité des examens et archivage | E4-01 à E4-05, fin E2-09 | F-70, F-80, EP-11 |
| **9** | 19–20 | Correction (1) | E5-01 à E5-04 | F-100, F-101, F-102, EP-12 |
| **10** | 21–22 | Correction (2) — **fin des exigences M** | E5-05 à E5-09 ; recette interne des 26 M | F-103, F-104, F-109, F-111 |
| **11** | 23–24 | Compléments S (1) | E3-09, E1-12, E2-10, E2-11, E3-11 | F-04, F-22, F-32, F-52, EP-10 |
| **12** | 25–26 | Compléments S (2) | E2-12, E2-13, E5-10, E5-11, E5-12 | F-13, F-14, F-105, F-106, F-107 |
| **13** | 27–28 | Compléments S (3) | E4-06 à E4-09, E3-10, E5-13 | F-62, F-71, F-72, F-81, F-82, F-110 |
| **14** | 29–30 | Paiement (1) | E6-01 à E6-05 (environnement sandbox de l'agrégateur retenu) | F-90, F-91, F-92, F-95 |
| **15** | 31–32 | Paiement (2) | E6-06 à E6-08 | F-96, F-97, F-99 |
| **16** | 33–34 | IA (1) | E7-01 à E7-04 | F-112, F-115, F-116, EP-14 |
| **17** | 35–36 | IA (2) | E7-05 à E7-07 | F-108, F-113, F-114 |
| **18** | 37–38 | Mobile | E8-01, E8-02 | ENF-06 |
| **19** | 39–40 | Durcissement | E8-04 : charge, audit OWASP, accessibilité, performance 3G, restauration | ENF-01 à ENF-05, ENF-08 |
| Pilote | 41–46 | Recette et pilote (CDC §8.2 phase 4) | 1 école, 1 collège, 1 lycée, 1 université ; questionnaire de satisfaction (≥ 80 %) | CDC §8.4 |
| Déploiement | 47–50 | Mise en production et formation des référents | — | CDC §8.2 phase 5 |

Les exigences **C** (F-15, F-42, F-63, F-93, F-94, F-98) sont planifiées en **V2**, pendant la période de maintenance (CDC §8.2 phase 6).

## 3. Jalons et critères de passage

| Jalon | Fin du sprint | Critère |
|---|---|---|
| J0 — Conception validée | 0 | Décisions D-01 à D-08 arbitrées ; ce dossier approuvé |
| J1 — Socle sûr | 3 | Tests d'isolation verts sur tous les endpoints existants ; sauvegarde restaurée avec succès |
| J2 — Chaîne documentaire | 8 | Un document va de la création à l'archive, en passant par la validation, la publication et la recherche, dans deux établissements isolés |
| **J3 — V1 « M » complète** | 10 | 26/26 exigences M démontrées sur scénarios de test (CDC §8.4) |
| J4 — V1 complète | 18 | Exigences S retenues livrées |
| J5 — Prêt pour le pilote | 19 | Aucune anomalie bloquante ou majeure ; tests de charge et audit OWASP concluants ; couverture ≥ 70 % du code métier |

## 4. Pistes parallèles possibles (option A)

Avec 6 développeurs, à partir du sprint 4 : piste **documentaire** (sprints 4 à 8) et piste **évaluation** (création des évaluations, barèmes et sessions de correction dès le sprint 5, sur des sujets non encore verrouillés), qui convergent au sprint 8 sur l'espace confidentiel. Les M seraient alors terminés au sprint 7.
