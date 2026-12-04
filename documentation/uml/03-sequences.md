# UML 03 — Diagrammes de séquence

> Les quinze processus demandés au PM §8. Participants : **UI** (web ou mobile), **API** (vue DRF), **AuthZ** (moteur d'autorisation), **SVC** (service métier), **BD** (MariaDB), **S3** (stockage objet), **OS** (OpenSearch), **Q** (file Celery/Redis), **W** (worker).

## 1. Authentification

```mermaid
sequenceDiagram
    autonumber
    actor U as Utilisateur
    participant UI
    participant API as API /auth
    participant SVC as AuthService
    participant BD as MariaDB
    U->>UI: identifiant + mot de passe
    UI->>API: POST /auth/login
    API->>API: limitation de débit (IP + identifiant)
    API->>SVC: authentifier()
    SVC->>BD: lire utilisateur, appartenances, rôles
    SVC->>SVC: vérifier hachage Argon2
    alt identifiants invalides
        SVC->>BD: journal_connexion(échec), compteur++
        API-->>UI: 401 message générique
    else profil exigeant la 2FA
        API-->>UI: 200 {etape: "2fa", jeton_intermediaire}
        U->>UI: code TOTP
        UI->>API: POST /auth/2fa
        API->>SVC: verifier_totp()
    end
    SVC->>BD: journal_connexion(succès)
    API-->>UI: jeton d'accès (10 min) + cookie refresh HttpOnly + établissements autorisés
    UI->>UI: choix de l'établissement actif (en-tête X-Etablissement)
```

## 2. Création d'un document

```mermaid
sequenceDiagram
    autonumber
    actor EA as Enseignant
    participant UI as Éditeur
    participant API
    participant AuthZ
    participant SVC as DocumentService
    participant BD as MariaDB
    EA->>UI: choisir type et modèle
    UI->>API: POST /documents {modele, rattachements}
    API->>AuthZ: check(creer_document, contexte)
    AuthZ-->>API: autorisé (affectation F-05)
    API->>SVC: creer()
    SVC->>BD: BEGIN
    SVC->>BD: INSERT document (BROUILLON), version 0.1, auteur, historique
    SVC->>BD: INSERT outbox(document_cree)
    SVC->>BD: COMMIT
    API-->>UI: 201 + entête institutionnel pré-rempli
    loop sauvegarde automatique (toutes les 10 s si modifié)
        UI->>API: PATCH /documents/{id}/contenu (If-Match: révision)
        API->>SVC: enregistrer_brouillon()
        alt révision obsolète (co-auteur)
            API-->>UI: 412 conflit → fusion proposée
        else
            SVC->>BD: UPDATE version brouillon
            API-->>UI: 200 nouvelle révision
        end
    end
```

## 3. Soumission d'un document

```mermaid
sequenceDiagram
    autonumber
    actor EA as Auteur
    participant API
    participant AuthZ
    participant WF as WorkflowService
    participant BD as MariaDB
    participant Q as File de tâches
    EA->>API: POST /documents/{id}/transitions {action: soumettre}
    API->>AuthZ: check(soumettre, document)
    API->>WF: appliquer_transition()
    WF->>BD: SELECT document FOR UPDATE
    WF->>WF: gardes : statut BROUILLON, métadonnées obligatoires, circuit actif
    alt garde non satisfaite
        API-->>EA: 422 liste des manquements
    else
        WF->>BD: version.figee = 1, empreinte SHA-256
        WF->>BD: INSERT validation (étape 1, échéance)
        WF->>BD: UPDATE document.statut = SOUMIS, INSERT historique_statut
        WF->>BD: INSERT outbox(document_soumis)
        WF->>BD: COMMIT
        WF->>Q: notifier(valideurs étape 1)
        API-->>EA: 200 statut SOUMIS
    end
```

## 4. Validation pédagogique

```mermaid
sequenceDiagram
    autonumber
    actor VP as Valideur désigné
    participant API
    participant AuthZ
    participant WF as WorkflowService
    participant BD as MariaDB
    participant Q as File de tâches
    VP->>API: GET /documents/{id}/versions/{v}
    API->>AuthZ: check(lire, version) — valideur de l'étape
    API-->>VP: version figée + commentaires
    VP->>API: POST /validations/{id}/decision {VALIDE, code_2fa}
    API->>WF: decider()
    WF->>WF: vérifier code 2FA (confirmation forte)
    WF->>BD: SELECT validation, document FOR UPDATE
    alt décision À RÉVISER ou REJET
        WF->>WF: commentaire obligatoire
        WF->>BD: statut A_REVISER, historique
    else VALIDE et étape suivante existe
        WF->>BD: signature, INSERT validation (étape n+1)
    else VALIDE, dernière étape
        WF->>BD: signature = SHA256(version ∥ valideur ∥ horodatage)
        alt type sensible (sujet, corrigé)
            WF->>BD: statut VERROUILLE
        else
            WF->>BD: statut VALIDE
        end
    end
    WF->>BD: INSERT outbox, COMMIT
    WF->>Q: notifier(auteurs)
    API-->>VP: 200
```

## 5. Publication d'un document

```mermaid
sequenceDiagram
    autonumber
    actor EA as Auteur
    participant API
    participant AuthZ
    participant PUB as PublicationService
    participant BD as MariaDB
    participant BEAT as Planificateur
    participant W as Worker index
    participant OS as OpenSearch
    EA->>API: POST /publications {document, cible, obligatoire, date}
    API->>AuthZ: check(publier, document, cible)
    API->>PUB: programmer()
    PUB->>BD: vérifier statut VALIDE (ou VERROUILLE + épreuve passée), licence
    alt non validé
        API-->>EA: 409 publication interdite sans validation
    else
        PUB->>BD: INSERT publication (PROGRAMMEE)
        API-->>EA: 201
    end
    BEAT->>PUB: publier_echues()
    PUB->>BD: UPDATE document PUBLIE, publication EFFECTIVE, outbox
    W->>BD: lire outbox (SKIP LOCKED)
    W->>OS: indexer(document, acl_lecture = [classe:x])
    W->>BD: outbox traité
```

## 6. Gestion des versions (comparaison et restauration)

```mermaid
sequenceDiagram
    autonumber
    actor EA as Auteur
    participant API
    participant SVC as VersionService
    participant BD as MariaDB
    EA->>API: GET /documents/{id}/versions
    API-->>EA: liste (numéro, date, auteur, statut, empreinte)
    EA->>API: GET /versions/{a}/diff/{b}
    SVC->>BD: lire contenus JSON a et b
    SVC->>SVC: diff structurel (blocs) + diff textuel
    API-->>EA: différences annotées
    EA->>API: POST /versions/{a}/restaurer
    SVC->>BD: document BROUILLON ? sinon refus
    SVC->>BD: INSERT nouvelle version = copie de a (origine = a)
    API-->>EA: 201 — l'historique n'est jamais réécrit
```

## 7. Sécurisation d'un sujet d'examen

```mermaid
sequenceDiagram
    autonumber
    actor EA as Auteur
    participant API
    participant SEC as ExamSecurityService
    participant KMS as Gestionnaire de clés
    participant S3 as Stockage objet
    participant BD as MariaDB
    participant BEAT as Planificateur
    EA->>API: POST /espace-confidentiel/sujets {fichier, date_epreuve}
    SEC->>KMS: générer clé de données (DEK), chiffrée par la clé maîtresse
    SEC->>SEC: chiffrer le fichier AES-256-GCM
    SEC->>S3: PUT objet chiffré (bucket privé)
    SEC->>BD: fichier.chiffre = 1, DEK chiffrée, confidentialite = CONFIDENTIEL
    SEC->>BD: acces_nominatif (auteur), journal_audit
    Note over SEC,BD: Aucune indexation de contenu dans OpenSearch
    EA->>API: désigner co-auteurs / valideurs autorisés
    actor X as Personne non désignée
    X->>API: GET /espace-confidentiel/sujets/{id}
    API->>SEC: check nominatif → refus
    SEC->>BD: evenement_securite(ACCES_REFUSE), alerte AE
    API-->>X: 404 (ne confirme pas l'existence)
    BEAT->>SEC: date d'épreuve + délai atteinte
    SEC->>BD: VERROUILLE → PUBLIE (si autorisé), outbox
```

## 8. Achat d'une ressource pédagogique

```mermaid
sequenceDiagram
    autonumber
    actor A as Acheteur
    participant UI
    participant API
    participant CAT as CatalogService
    participant PAY as PaymentService
    participant BD as MariaDB
    participant PSP as Agrégateur
    A->>UI: ajouter au panier, valider
    UI->>API: POST /commandes (Idempotency-Key)
    API->>CAT: prix_applicable(entree, acheteur)
    CAT->>BD: obligatoire pour l'acheteur ? sujet non passé ? consentement auteur ?
    alt ressource obligatoire pour l'acheteur
        API-->>UI: 409 déjà accessible gratuitement
    else
        CAT->>BD: INSERT commande + lignes (prix figés)
        UI->>API: POST /paiements {commande, moyen}
        API->>PAY: initier()
        PAY->>BD: INSERT transaction (INITIEE, clé d'idempotence)
        PAY->>PSP: créer paiement (montant, référence, URL retour, URL notification)
        PSP-->>PAY: URL / jeton de paiement
        API-->>UI: rediriger vers l'agrégateur
        A->>PSP: payer (Wave, Orange Money, Free Money, carte)
        PSP-->>UI: retour → « vérification en cours »
    end
```

## 9. Confirmation d'un paiement

```mermaid
sequenceDiagram
    autonumber
    participant PSP as Agrégateur
    participant API as Webhook /paiements/webhooks/{fournisseur}
    participant PAY as PaymentService
    participant BD as MariaDB
    participant Q as File de tâches
    PSP->>API: POST notification
    API->>PAY: authentifier_notification(signature)
    alt signature invalide
        PAY->>BD: evenement_securite(WEBHOOK_INVALIDE)
        API-->>PSP: 401
    else
        PAY->>BD: INSERT confirmation_paiement (empreinte) — UNIQUE
        alt déjà traitée
            API-->>PSP: 200 (aucun retraitement)
        else
            PAY->>PSP: GET statut transaction (serveur à serveur)
            PSP-->>PAY: PAYE, montant, devise
            PAY->>BD: BEGIN, SELECT transaction FOR UPDATE
            alt montant ou devise incohérents
                PAY->>BD: transaction ANOMALIE, COMMIT
            else
                PAY->>BD: transaction CONFIRMEE, commande PAYEE
                PAY->>BD: INSERT droit_telechargement (max, expiration), recu (numéro)
                PAY->>BD: COMMIT
                PAY->>Q: envoyer reçu (e-mail / SMS)
            end
            API-->>PSP: 200
        end
    end
```

## 10. Dépôt d'une copie

```mermaid
sequenceDiagram
    autonumber
    actor APP as Apprenant
    participant UI
    participant API
    participant GR as GradingService
    participant S3 as Stockage objet
    participant W as Worker fichiers
    participant BD as MariaDB
    APP->>UI: joindre PDF / photos / code
    UI->>API: POST /sessions-correction/{id}/copies (init)
    API->>GR: vérifier rattachement, session ouverte, date limite
    GR-->>UI: URL présignée de téléversement (zone quarantaine, 60 s par partie)
    UI->>S3: PUT parties (reprise possible)
    UI->>API: POST .../copies/{id}/terminer
    API->>W: analyser(fichier)
    W->>S3: lire, antivirus, type MIME, assembler photos en PDF, SHA-256
    W->>BD: copie DEPOSEE, original immuable, recu_le
    W->>BD: anonymat (numéro aléatoire) si session anonyme
    W-->>APP: accusé de réception (date, empreinte)
```

## 11. Anonymisation d'une copie

```mermaid
sequenceDiagram
    autonumber
    participant GR as GradingService
    participant KMS as Gestionnaire de clés
    participant BD as MariaDB
    actor COR as Correcteur
    actor PJ as Président de jury
    GR->>GR: numéro = aléatoire cryptographique (non séquentiel, unique par session)
    GR->>KMS: chiffrer(identité apprenant)
    GR->>BD: INSERT anonymat (numéro, identite_chiffree)
    Note over GR,BD: Copie papier : les pages de garde portant l'identité<br/>sont séparées du corps de copie au découpage
    COR->>GR: GET /copies (session)
    GR-->>COR: numéro d'anonymat uniquement (aucun champ identifiant)
    PJ->>GR: POST /sessions/{id}/anonymat/lever (après délibération)
    GR->>GR: vérifier rôle + délibération enregistrée
    GR->>KMS: déchiffrer identités
    GR->>BD: anonymat.leve_le, journal_audit
```

## 12. Correction d'une copie

```mermaid
sequenceDiagram
    autonumber
    actor COR as Correcteur
    participant UI as Interface de correction
    participant API
    participant AuthZ
    participant GR as GradingService
    participant BD as MariaDB
    COR->>UI: ouvrir la copie suivante
    UI->>API: GET /copies/{id}
    API->>AuthZ: correcteur désigné pour cette copie ?
    API-->>UI: PDF original (URL 60 s) + annotations + barème
    loop annotation et notation
        COR->>UI: annoter / saisir points question q
        UI->>API: PUT /copies/{id}/points {q, points}
        API->>GR: enregistrer_points()
        GR->>BD: CHECK 0 ≤ points ≤ max(q), note non verrouillée
        alt hors barème
            API-->>UI: 422 points supérieurs au maximum
        else
            GR->>BD: UPSERT point_question, historique_modification
            GR->>BD: recalcul total
            API-->>UI: 200 total
        end
    end
    COR->>API: POST /copies/{id}/terminer
    GR->>BD: double correction ? écart > seuil → arbitrage à créer
```

## 13. Assistance IA à la correction

```mermaid
sequenceDiagram
    autonumber
    actor COR as Correcteur
    participant API
    participant AI as AIService
    participant POL as Politique IA établissement
    participant ANO as Anonymiseur
    participant Q as File ia
    participant PROV as Fournisseur IA
    participant BD as MariaDB
    COR->>API: POST /ia/traitements {type: CORRECTION, copie}
    API->>AI: demander()
    AI->>POL: IA active ? fournisseur autorisé pour données apprenants ?
    alt non configuré / non autorisé
        API-->>COR: 409 SERVICE_NON_CONFIGURE (aucun résultat inventé)
    else
        AI->>BD: INSERT traitement_ia (EN_FILE)
        AI->>Q: tâche
        Q->>ANO: retirer nom, numéros, métadonnées du fichier
        ANO->>PROV: copie anonymisée + corrigé + barème
        PROV-->>AI: proposition (points par question, commentaires)
        AI->>AI: borner au barème, ajouter les limites
        AI->>BD: INSERT proposition_ia (PROPOSEE), traitement TERMINE
        API-->>COR: proposition affichée dans le panneau IA
    end
```

## 14. Validation humaine d'une proposition de note

```mermaid
sequenceDiagram
    autonumber
    actor COR as Correcteur
    participant API
    participant AI as AIService
    participant GR as GradingService
    participant BD as MariaDB
    COR->>API: POST /ia/propositions/{id}/valider {decision, valeurs}
    API->>AI: valider()
    AI->>BD: INSERT validation_humaine (décision, valeur finale, correcteur, date)
    alt ACCEPTEE ou MODIFIEE
        AI->>GR: enregistrer_points(origine = IA_VALIDEE, validation_humaine_id)
        GR->>BD: CHECK barème, UPSERT point_question
    else REJETEE
        AI->>BD: proposition REJETEE (aucun point créé)
    end
    API-->>COR: 200
    Note over BD: Contrainte : point_question.origine = IA_VALIDEE<br/>exige validation_humaine_id NOT NULL
```

## 15. Restitution des résultats

```mermaid
sequenceDiagram
    autonumber
    actor EA as Enseignant responsable
    participant API
    participant GR as GradingService
    participant W as Worker exports
    participant S3 as Stockage objet
    participant BD as MariaDB
    participant BEAT as Planificateur
    participant SCO as Logiciel de scolarité
    actor APP as Apprenant
    EA->>API: POST /sessions/{id}/restitution {date}
    GR->>BD: toutes copies corrigées ? arbitrages clos ?
    alt incomplet
        API-->>EA: 409 liste des copies restantes
    else
        GR->>BD: notes verrouillées (si délibération enregistrée), restitution PROGRAMMEE
        GR->>W: générer copies annotées
        W->>S3: lire original + calque d'annotations → PDF annoté (objet distinct)
    end
    BEAT->>GR: date atteinte
    GR->>BD: restitution EFFECTUEE, ouverture fenêtre de révision
    GR-->>APP: notification « copie disponible »
    EA->>API: GET /sessions/{id}/export?format=xlsx
    GR->>SCO: webhook signé (notes) — si intégration configurée
```
