# PROJECT_STATUS

_Dernière mise à jour : 4 décembre 2026_

## État général

**Phase 1 — Analyse et conception : livrée, en attente de validation.**
Phase 2 (socle technique) : non commencée — elle démarrera après l'arbitrage des décisions D-01 à D-08 (`documentation/gestion-projet/13-ambiguites.md`).

## Modules implémentés

Aucun. Aucune ligne de code applicatif n'a été écrite ; aucune fonctionnalité n'est opérationnelle.

## Ce qui a été produit et vérifié

| Élément | Vérification effectuée |
|---|---|
| 56 diagrammes Mermaid (UML, MCD, cartographies) | Tous rendus sans erreur par `mmdc` (mermaid-cli) |
| Modèle physique MariaDB (103 tables, 227 FK, 11 déclencheurs, 4 vues) | Contrôle statique : tables et colonnes référencées existantes, clés référencées uniques, index sur colonnes existantes, ordre de création, noms de contraintes uniques. **Non exécuté sur un serveur MariaDB** (aucun serveur disponible dans l'environnement de conception) |
| Dictionnaire des données | Généré depuis le SQL (640 colonnes) |
| Matrice de traçabilité | Les 60 exigences et leurs priorités comparées automatiquement au tableau du cahier des charges : identiques |
| Maquettes HTML | Ouvertes dans un navigateur sans erreur JavaScript ; écrans contrôlés visuellement |

## Fonctionnalités restantes

Toutes (60 exigences F, 13 ENF, 19 EP). Voir `REQUIREMENTS_TRACEABILITY.md`.

## Décisions architecturales proposées (à valider)

1. Monolithe modulaire Django, 22 applications, dépendances contrôlées.
2. Multi-tenant : base partagée + `etablissement_id` + FK composites + 5 barrières.
3. MariaDB 11.8 LTS, Django 5.2 LTS.
4. Stockage objet en API S3 pure ; MinIO communautaire déconseillé en production (plus maintenu).
5. Outbox transactionnelle pour synchroniser OpenSearch.
6. Chiffrement applicatif des sujets, corrigés et copies.
7. Moteur d'autorisation unique ; aucun accès au contenu confidentiel par rôle d'administration.
8. Supertype `cible_pedagogique` pour des FK réelles sur les cibles de publication et d'affectation.

## Dépendances externes à obtenir

Identifiants sandbox d'un agrégateur de paiement · passerelle SMS · hébergeur · serveur SMTP · (facultatif) fournisseur d'IA autorisé.

## Anomalies identifiées

Aucune anomalie logicielle (pas de code). Points d'attention du cahier des charges : voir AMB-01 (saisie des notes hors périmètre vs F-104) et le planning (14 semaines insuffisantes pour les M avec 4 développeurs).

## Résultats des tests

Aucun test applicatif (pas de code). Les contrôles de la documentation sont listés ci-dessus.

## Prochaines étapes

1. Revue du dossier par la maîtrise d'ouvrage ; arbitrage D-01 à D-08.
2. Sprint 1 : initialisation du dépôt, Docker Compose, exécution du modèle sur MariaDB 11.8, modèles Django et premières migrations, CI avec tests sur MariaDB.
