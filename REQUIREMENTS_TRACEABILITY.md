# REQUIREMENTS_TRACEABILITY — Matrice de traçabilité des exigences

> Relie chaque exigence **effectivement définie** dans le cahier des charges (60 exigences, de F-01 à F-116) à son module, sa priorité MoSCoW (inchangée), ses règles de gestion, ses composants techniques, ses endpoints, ses interfaces et ses tests.
>
> **État au 4 décembre 2026 : sprint 1 (socle technique) écrit.** Sauf mention contraire, les colonnes « composants », « endpoints », « interfaces » et « tests » décrivent ce qui est **prévu**. La colonne « Validation » indique ce qui est confirmé par la CI sur MariaDB. La colonne « Statut » passera à *En cours*, *Implémenté*, puis *Validé* au fil des sprints ; la colonne « Validation » recevra la référence du rapport de test.
>
> Les composants sont des applications Django sous `backend/apps/<app>/` ; les endpoints sont préfixés par `/api/v1/`. Les sprints renvoient au plan `documentation/gestion-projet/11-plan-sprints.md`.

## Synthèse

| Priorité | Nombre | Cible |
|---|---|---|
| M | 26 | V1 — obligatoires avant recette |
| S | 28 | V1 selon capacité, sinon V1.x |
| C | 6 | V2 |
| **Total** | **60** | |

## Matrice détaillée


### M1 — Utilisateurs et structures

| Réf. | Prio. | Règles de gestion | Composants (`backend/apps/`) | Endpoints prévus | Interfaces | Tests prévus | Sprint | Statut | Validation |
|---|---|---|---|---|---|---|---|---|---|
| F-01 | **M** | RG-01, RG-02 | institutions, academic | `/api/v1/etablissements/, /api/v1/structures/{type}/` | Paramétrage institutionnel | `test_structures_crud, test_isolation_structures` | S3 | Partiel (S1) : établissements, référentiels pays/régions/types ; structures pédagogiques au S3 | CI verte sur MariaDB 11.8 (tests/test_etablissements.py) |
| F-02 | **M** | RG-04 | accounts | `/api/v1/utilisateurs/, /api/v1/imports/utilisateurs/` | Gestion des comptes, assistant d'import | `test_import_csv_rapport, test_import_doublons` | S2–S3 | Implémenté (S2) : création individuelle, rattachement d'un compte existant, import CSV/Excel avec simulation | CI verte sur MariaDB 11.8 (tests/test_comptes.py, tests_purs/test_importation.py) |
| F-03 | **M** | RG-40 | accounts | `/api/v1/auth/login/, /auth/refresh/, /auth/password-reset/, /auth/2fa/` | Connexion, mot de passe oublié | `test_login_throttle, test_reset_token_usage_unique` | S2 | Implémenté (S1-S2) sauf envoi par SMS : connexion, jetons, double authentification, réinitialisation par e-mail ; SMS en attente d'une passerelle (AMB-13) | CI verte sur MariaDB 11.8 (test_authentification, test_deux_facteurs, test_reinitialisation) |
| F-04 | **S** | RG-04 | accounts (sso) | `/api/v1/auth/sso/{fournisseur}/` | Connexion SSO | `test_oidc_liaison_compte` | S11 | À faire | — |
| F-05 | **M** | RG-02 | academic | `/api/v1/affectations-enseignants/` | Affectations | `test_affectation_conditionne_droits` | S3 | À faire | — |

### M2 — Création de documents

| Réf. | Prio. | Règles de gestion | Composants (`backend/apps/`) | Endpoints prévus | Interfaces | Tests prévus | Sprint | Statut | Validation |
|---|---|---|---|---|---|---|---|---|---|
| F-10 | **M** | — | documents, exports | `/api/v1/documents/, /documents/{id}/contenu/, /documents/{id}/export/` | Éditeur | `test_autosave, test_export_pdf_latex` | S5 | À faire | — |
| F-11 | **M** | RG-05 | doc_templates | `/api/v1/modeles/` | Bibliothèque des modèles | `test_modele_impose_metadonnees` | S5 | À faire | — |
| F-12 | **M** | — | doc_templates, institutions | `/api/v1/documents/{id}/entete/` | Éditeur (entête) | `test_entete_contexte` | S5 | À faire | — |
| F-13 | **S** | — | assessments | `/api/v1/banques-questions/, /sujets/generer/` | Banque de questions | `test_tirage_reproductible` | S12 | À faire | — |
| F-14 | **S** | — | documents (collab) | `/api/v1/documents/{id}/commentaires/, /verrou/` | Éditeur (commentaires) | `test_verrou_optimiste_conflit` | S12 | À faire | — |
| F-15 | **C** | RG-33, RP-11 | ai | `/api/v1/ia/propositions/` | Assistance IA | `test_proposition_non_inseree_sans_action` | V2 | À faire | — |

### M3 — Import et numérisation

| Réf. | Prio. | Règles de gestion | Composants (`backend/apps/`) | Endpoints prévus | Interfaces | Tests prévus | Sprint | Statut | Validation |
|---|---|---|---|---|---|---|---|---|---|
| F-20 | **M** | — | files | `/api/v1/fichiers/ (tus/multipart)` | Import (glisser-déposer) | `test_mime_reel, test_taille_max, test_antivirus, test_reprise` | S4 | À faire | — |
| F-21 | **M** | RP-04 | files | `/api/v1/fichiers/{id}/apercu/` | Visionneuse | `test_apercu_confidentiel_filigrane` | S4 | À faire | — |
| F-22 | **S** | — | files (ocr) | `/api/v1/fichiers/{id}/ocr/` | Import (OCR) | `test_ocr_tache_indexe_texte` | S11 | À faire | — |

### M4 — Classement et métadonnées

| Réf. | Prio. | Règles de gestion | Composants (`backend/apps/`) | Endpoints prévus | Interfaces | Tests prévus | Sprint | Statut | Validation |
|---|---|---|---|---|---|---|---|---|---|
| F-30 | **M** | RG-06 | documents, academic | `/api/v1/documents/{id}/rattachements/` | Formulaire de métadonnées | `test_coherence_chapitre_discipline` | S4 | À faire | — |
| F-31 | **M** | RG-06 | documents (metadata) | `/api/v1/documents/{id}/metadonnees/?format=dc|lom` | Formulaire de métadonnées | `test_soumission_bloquee_metadonnee_manquante, test_export_dublin_core` | S4 | À faire | — |
| F-32 | **S** | — | documents (taxonomy) | `/api/v1/mots-cles/, /taxonomies/` | Espace documentaliste | `test_taxonomie_controlee` | S11 | À faire | — |

### M5 — Recherche et consultation

| Réf. | Prio. | Règles de gestion | Composants (`backend/apps/`) | Endpoints prévus | Interfaces | Tests prévus | Sprint | Statut | Validation |
|---|---|---|---|---|---|---|---|---|---|
| F-40 | **M** | RP-04, RG-03 | search | `/api/v1/recherche/` | Barre de recherche, bibliothèque | `test_recherche_ne_revele_pas_confidentiel, test_facettes_filtrees` | S7 | À faire | — |
| F-41 | **M** | — | search | `/api/v1/recherche/?niveau=&discipline=…` | Bibliothèque (filtres) | `test_filtres_combines` | S7 | À faire | — |
| F-42 | **C** | — | search, ai | `/api/v1/favoris/, /historique/, /recommandations/` | Bibliothèque | `test_favoris (si anticipé)` | V2 | À faire | — |

### M6 — Versions et validation

| Réf. | Prio. | Règles de gestion | Composants (`backend/apps/`) | Endpoints prévus | Interfaces | Tests prévus | Sprint | Statut | Validation |
|---|---|---|---|---|---|---|---|---|---|
| F-50 | **M** | RG-15, RP-03 | documents (versions) | `/api/v1/documents/{id}/versions/, /versions/{a}/diff/{b}/, /restaurer/` | Gestion des versions | `test_version_immuable, test_restauration_cree_version` | S6 | À faire | — |
| F-51 | **M** | RG-07…RG-14 | workflows | `/api/v1/documents/{id}/transitions/, /api/v1/workflows/` | Espace de validation, paramétrage | `test_publication_sans_validation_refusee, test_version_soumise_figee` | S6 | À faire | — |
| F-52 | **S** | — | notifications | `/api/v1/notifications/` | Centre de notifications | `test_notification_changement_statut` | S6 (in-app) / S11 (e-mail, SMS) | À faire | — |

### M7 — Partage et diffusion

| Réf. | Prio. | Règles de gestion | Composants (`backend/apps/`) | Endpoints prévus | Interfaces | Tests prévus | Sprint | Statut | Validation |
|---|---|---|---|---|---|---|---|---|---|
| F-60 | **M** | RG-12, RG-14, RG-19 | sharing | `/api/v1/publications/` | Publication | `test_publication_programmee, test_cible_classe` | S7 | À faire | — |
| F-61 | **M** | RG-02 | sharing | `/api/v1/partages/` | Partage | `test_partage_lecture_vs_modification` | S7 | À faire | — |
| F-62 | **S** | RG-16, RG-17 | sharing | `/api/v1/bibliotheque-ouverte/` | Bibliothèque inter-établissements | `test_licence_obligatoire` | S13 | À faire | — |
| F-63 | **C** | — | integrations | `/api/v1/lti/, /documents/{id}/export/scorm/` | — | `test_scorm_manifest` | V2 | À faire | — |

### M8 — Sécurisation des évaluations

| Réf. | Prio. | Règles de gestion | Composants (`backend/apps/`) | Endpoints prévus | Interfaces | Tests prévus | Sprint | Statut | Validation |
|---|---|---|---|---|---|---|---|---|---|
| F-70 | **M** | RG-03, RG-18, RP-02, RP-04, RP-05 | exam_security, audit | `/api/v1/espace-confidentiel/, /acces-nominatifs/` | Espace sécurisé des examens | `test_apprenant_sujet_verrouille_refuse, test_admin_plateforme_sans_acces_contenu, test_minio_sans_url_presignee` | S8 | À faire | — |
| F-71 | **S** | — | exam_security | `/api/v1/fichiers/{id}/telecharger/ (filigrane)` | Espace sécurisé | `test_filigrane_nominatif` | S13 | À faire | — |
| F-72 | **S** | RG-11 | exam_security, sharing | `(tâche programmée)` | Espace sécurisé | `test_publication_corrige_apres_epreuve` | S13 | À faire | — |

### M9 — Archivage et statistiques

| Réf. | Prio. | Règles de gestion | Composants (`backend/apps/`) | Endpoints prévus | Interfaces | Tests prévus | Sprint | Statut | Validation |
|---|---|---|---|---|---|---|---|---|---|
| F-80 | **M** | RG-13 | archives | `/api/v1/annees/{id}/cloturer/, /documents/{id}/reconduire/` | Gestion des archives | `test_archive_lecture_seule, test_reconduction` | S8 | À faire | — |
| F-81 | **S** | — | analytics | `/api/v1/tableaux-de-bord/{profil}/` | Tableaux de bord | `test_indicateurs_sql` | S13 | À faire | — |
| F-82 | **S** | — | analytics | `/api/v1/rapports/activite/` | Rapports | `test_export_rapport_xlsx` | S13 | À faire | — |

### M10 — Paiement

| Réf. | Prio. | Règles de gestion | Composants (`backend/apps/`) | Endpoints prévus | Interfaces | Tests prévus | Sprint | Statut | Validation |
|---|---|---|---|---|---|---|---|---|---|
| F-90 | **S** | RG-19, RG-21, RG-22 | catalog | `/api/v1/catalogue/, /modes-acces/` | Catalogue | `test_document_obligatoire_reste_gratuit, test_sujet_non_passe_invendable` | S14 | À faire | — |
| F-91 | **S** | RG-20, RG-28 | catalog | `/api/v1/tarifs/, /packs/` | Tableau de bord financier | `test_seul_financier_fixe_prix, test_montant_decimal` | S14 | À faire | — |
| F-92 | **S** | RG-23, RG-25, RP-06, RP-07 | payments | `/api/v1/commandes/, /paiements/, /paiements/webhooks/{fournisseur}/` | Panier, paiement | `test_webhook_signature, test_webhook_idempotent` | S14 | À faire | — |
| F-93 | **C** | — | payments | `/api/v1/abonnements/` | — | `—` | V2 | À faire | — |
| F-94 | **C** | — | catalog | `/api/v1/codes-promo/` | — | `—` | V2 | À faire | — |
| F-95 | **S** | RG-23, RG-28 | payments | `/api/v1/telechargements/{jeton}/` | Historique d'achats | `test_paiement_en_attente_aucun_acces, test_lien_expire` | S14 | À faire | — |
| F-96 | **S** | RG-26 | payments | `/api/v1/recus/` | Historique d'achats | `test_numerotation_recus` | S15 | À faire | — |
| F-97 | **S** | — | payments, files | `(génération à la volée)` | — | `test_filigrane_acheteur` | S15 | À faire | — |
| F-98 | **C** | — | payments | `/api/v1/repartitions/` | — | `—` | V2 | À faire | — |
| F-99 | **S** | RG-20 | payments, analytics | `/api/v1/finances/tableau-de-bord/, /finances/export/` | Tableau de bord financier | `test_export_comptable_csv` | S15 | À faire | — |

### M11 — Correction des copies

| Réf. | Prio. | Règles de gestion | Composants (`backend/apps/`) | Endpoints prévus | Interfaces | Tests prévus | Sprint | Statut | Validation |
|---|---|---|---|---|---|---|---|---|---|
| F-100 | **M** | — | grading, assessments | `/api/v1/sessions-correction/, /baremes/` | Espace de correction | `test_session_liee_bareme` | S9 | À faire | — |
| F-101 | **M** | — | grading | `/api/v1/sessions-correction/{id}/copies/, /lots-numerisation/` | Dépôt de copie, numérisation | `test_depot_apres_date_limite, test_decoupage_qr` | S9 | À faire | — |
| F-102 | **M** | RG-36 | grading | `/api/v1/sessions-correction/{id}/anonymat/` | Espace de correction | `test_copie_anonyme_ne_revele_pas_identite, test_levee_anonymat_tracee` | S9 | À faire | — |
| F-103 | **M** | RP-09 | grading | `/api/v1/copies/{id}/annotations/` | Interface de correction | `test_annotation_separee_original` | S10 | À faire | — |
| F-104 | **M** | RP-08, RG-29, RG-30, RG-31 | grading | `/api/v1/copies/{id}/points/` | Interface de correction | `test_note_ne_depasse_pas_bareme, test_note_verrouillee` | S10 | À faire | — |
| F-105 | **S** | — | grading | `/api/v1/sessions-correction/{id}/auto-correction/` | Interface de correction | `test_qcm_auto_modifiable` | S12 | À faire | — |
| F-106 | **S** | RG-37 | grading | `/api/v1/affectations-correcteurs/, /arbitrages/` | Espace de correction | `test_arbitrage_seuil` | S12 | À faire | — |
| F-107 | **S** | — | grading, analytics | `/api/v1/sessions-correction/{id}/avancement/` | Espace de correction | `test_stats_par_question` | S12 | À faire | — |
| F-108 | **S** | RG-34, RG-35 | ai (similarity) | `/api/v1/rapports-similitude/` | Espace de correction | `test_aucune_sanction_auto, test_copie_anonymisee_avant_envoi` | S17 | À faire | — |
| F-109 | **M** | RG-39 | grading | `/api/v1/sessions-correction/{id}/restitution/` | Espace apprenant | `test_restitution_programmee` | S10 | À faire | — |
| F-110 | **S** | RG-38 | grading | `/api/v1/demandes-revision/` | Espace apprenant | `test_revision_hors_delai_refusee` | S13 | À faire | — |
| F-111 | **M** | RG-30 | grading, integrations | `/api/v1/sessions-correction/{id}/export/, /api/v1/integrations/scolarite/notes/` | Espace de correction | `test_export_xlsx_csv, test_webhook_notes_signe` | S10 | À faire | — |
| F-112 | **S** | RG-33, RG-35 | ai | `/api/v1/ia/traitements/, /ia/propositions/{id}/valider/` | Panneau IA de correction | `test_proposition_ia_non_definitive_sans_validation` | S16 | À faire | — |
| F-113 | **S** | RG-34 | ai | `/api/v1/ia/indices-generation/` | Rapport de similitude | `test_indice_presente_avec_limites` | S17 | À faire | — |
| F-114 | **S** | RG-35 | ai, files | `/api/v1/ia/transcriptions/` | Interface de correction | `test_service_htr_non_configure_signale` | S17 | À faire | — |
| F-115 | **S** | RG-33 | ai | `/api/v1/ia/retours/` | Interface de correction | `test_retour_modifiable_avant_envoi` | S16 | À faire | — |
| F-116 | **S** | — | ai, analytics | `/api/v1/ia/syntheses-classe/` | Tableau de bord enseignant | `test_synthese_tracee` | S16 | À faire | — |

## Exigences non fonctionnelles

| Réf. | Domaine | Composants | Vérification prévue | Sprint | Statut |
|---|---|---|---|---|---|
| ENF-01 | Sécurité | accounts, audit, config | ZAP + revue OWASP Top 10, tests de permissions | Continu, audit S19 | À faire |
| ENF-02 | Données personnelles | accounts (consentements), audit | Registre des traitements, validation juridique | S3, S19 | À faire |
| ENF-03 | Performance | search, frontend | Lighthouse Slow 3G ; k6 sur 100 000 documents | S7, S19 | À faire |
| ENF-04 | Montée en charge | infrastructure | k6, 10 000 utilisateurs virtuels | S19 | À faire |
| ENF-05 | Disponibilité, sauvegardes | infrastructure, database/scripts | Test de restauration chronométré | S1, S19 | Test de sauvegarde/restauration exécuté et conforme en CI (S1) |
| ENF-06 | Hors ligne | frontend (PWA), mobile | Tests de synchronisation | S7 (PWA), S18 | À faire |
| ENF-07 | Ergonomie | frontend | Tests utilisateurs pilote | Continu | À faire |
| ENF-08 | Accessibilité WCAG 2.1 AA | frontend | axe-core en CI + audit manuel | Continu | À faire |
| ENF-09 | Multilinguisme, RTL | frontend, documents | Tests i18n, rendu RTL | S1, S5 | Partiel : interface FR/EN (S1) ; RTL au S5 |
| ENF-10 | Interopérabilité | api, integrations | Validation du schéma OpenAPI en CI | Continu | À faire |
| ENF-11 | Maintenabilité ≥ 70 % | tous | Seuil de couverture bloquant en CI | Continu | Couverture 91 % en CI (S1) |
| ENF-12 | Propriété intellectuelle | documents | Licence obligatoire | S4 | À faire |
| ENF-13 | Sécurité des paiements | payments | Tests de rejeu et de signature | S14 | À faire |

## Exigences ajoutées par le prompt maître

Voir `documentation/analyse/02-exigences.md` §3 (EP-01 à EP-19). Elles sont planifiées comme suit : EP-01, EP-02 (S1–S2) ; EP-03, EP-05, EP-06 (S3) ; EP-04, EP-07 (S5) ; EP-08 (S4) ; EP-09 (S6) ; EP-11, EP-12 (S8–S10) ; EP-17 (S7) ; EP-10, EP-13, EP-14, EP-16, EP-18 (S11–S17) ; EP-15 (V2) ; EP-19 (continu).
