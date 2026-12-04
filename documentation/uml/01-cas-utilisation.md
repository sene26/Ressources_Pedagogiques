# UML 01 — Cas d'utilisation

> Diagrammes en **Mermaid** (rendus par GitHub, GitLab et la plupart des éditeurs Markdown ; modifiables comme du texte). Mermaid n'a pas de type « cas d'utilisation » natif : les acteurs sont représentés par des rectangles « «acteur» », les cas d'utilisation par des formes arrondies, le système par un cadre. Les relations `include` et `extend` sont des flèches pointillées étiquetées.

## 1. Diagramme global

```mermaid
flowchart LR
    AP["«acteur»<br/>Administrateur plateforme"]
    AE["«acteur»<br/>Administrateur d'établissement"]
    VP["«acteur»<br/>Valideur pédagogique"]
    EA["«acteur»<br/>Enseignant auteur"]
    CA["«acteur»<br/>Co-auteur"]
    APP["«acteur»<br/>Apprenant"]
    PAR["«acteur»<br/>Parent / tuteur"]
    DOC["«acteur»<br/>Documentaliste"]
    GF["«acteur»<br/>Gestionnaire financier"]

    subgraph SYS["Plateforme de gestion des documents pédagogiques"]
        UC1(["M1 Gérer établissements, structures, comptes"])
        UC2(["M2 Créer un document depuis un modèle"])
        UC3(["M3 Importer et prévisualiser des fichiers"])
        UC4(["M4 Classer et décrire un document"])
        UC5(["M5 Rechercher et consulter"])
        UC6(["M6 Soumettre / valider / versionner"])
        UC7(["M7 Publier et partager"])
        UC8(["M8 Sécuriser un sujet d'examen"])
        UC9(["M9 Archiver, reconduire, piloter"])
        UC10(["M10 Vendre et acheter des ressources"])
        UC11(["M11 Collecter, corriger, restituer des copies"])
        UCIA(["Assistance IA (création, correction)"])
    end

    HOR["«acteur système»<br/>Horloge / planificateur"]
    PSP["«acteur externe»<br/>Agrégateur de paiement"]
    SIA["«acteur externe»<br/>Service d'IA"]
    SCO["«acteur externe»<br/>Logiciel de scolarité"]

    AP --- UC1
    AE --- UC1 & UC7 & UC9 & UC10
    EA --- UC2 & UC3 & UC4 & UC6 & UC7 & UC8 & UC11 & UCIA
    CA --- UC2 & UC6
    VP --- UC6 & UC8
    APP --- UC5 & UC10 & UC11
    PAR --- UC5 & UC10
    DOC --- UC4 & UC9
    GF --- UC10
    UC7 --- HOR
    UC8 --- HOR
    UC10 --- PSP
    UCIA --- SIA
    UC11 --- SCO
```

## 2. Diagrammes par module

### M1 — Utilisateurs et structures

```mermaid
flowchart LR
    AP["«acteur» Admin plateforme"]
    AE["«acteur» Admin établissement"]
    U["«acteur» Tout utilisateur"]
    PAR["«acteur» Parent"]
    subgraph M1["Module 1"]
        a(["Gérer pays, régions, types, référentiels nationaux"])
        b(["Créer un établissement et son premier administrateur"])
        c(["Gérer cycles, classes, filières, départements, UE, EC"])
        d(["Gérer années académiques"])
        e(["Créer un compte"])
        f(["Importer des comptes CSV / Excel"])
        g(["Attribuer des rôles et périmètres"])
        h(["Affecter un enseignant — F-05"])
        i(["Rattacher apprenants et parents"])
        j(["S'authentifier — F-03"])
        k(["Réinitialiser son mot de passe"])
        l(["Changer d'établissement actif"])
        m(["Se connecter par SSO — F-04 (S)"])
        n(["Donner un consentement pour un mineur"])
        o(["Activer la double authentification"])
    end
    AP --- a & b
    AE --- c & d & e & f & g & h & i
    U --- j & k & l & m & o
    PAR --- n
    f -. "«include»" .-> e
    m -. "«extend»" .-> j
```

### M2 — Création de documents

```mermaid
flowchart LR
    EA["«acteur» Enseignant auteur"]
    CA["«acteur» Co-auteur"]
    AE["«acteur» Admin établissement"]
    SIA["«acteur ext.» Service IA"]
    subgraph M2["Module 2"]
        a(["Créer un document depuis un modèle — F-11"])
        b(["Rédiger dans l'éditeur riche — F-10"])
        c(["Insérer une formule LaTeX, du code, un tableau"])
        d(["Générer l'entête institutionnel — F-12"])
        e(["Prévisualiser et exporter PDF / DOCX / HTML"])
        f(["Gérer une banque de questions — F-13 (S)"])
        g(["Générer un sujet par tirage aléatoire — F-13 (S)"])
        h(["Co-éditer et commenter — F-14 (S)"])
        i(["Demander une proposition à l'IA — F-15 (C)"])
        j(["Administrer les modèles"])
    end
    EA --- a & b & e & f & g & h & i
    CA --- b & h
    AE --- j
    a -. "«include»" .-> d
    b -. "«extend»" .-> c
    i --- SIA
```

### M3 — Import et numérisation

```mermaid
flowchart LR
    EA["«acteur» Enseignant auteur"]
    U["«acteur» Utilisateur autorisé"]
    subgraph M3["Module 3"]
        a(["Téléverser un ou plusieurs fichiers — F-20"])
        b(["Reprendre un téléversement interrompu"])
        c(["Contrôler type, taille, antivirus"])
        d(["Prévisualiser sans télécharger — F-21"])
        e(["Extraire le texte par OCR — F-22 (S)"])
        f(["Ajouter une ressource externe (lien)"])
    end
    EA --- a & f
    U --- d
    a -. "«include»" .-> c
    b -. "«extend»" .-> a
    e -. "«extend»" .-> a
```

### M4 — Classement et métadonnées

```mermaid
flowchart LR
    EA["«acteur» Enseignant auteur"]
    DOC["«acteur» Documentaliste"]
    subgraph M4["Module 4"]
        a(["Rattacher au référentiel — F-30"])
        b(["Renseigner les métadonnées — F-31"])
        c(["Exporter en Dublin Core / LOM"])
        d(["Gérer mots-clés et taxonomie — F-32 (S)"])
        e(["Corriger le classement d'un document"])
    end
    EA --- a & b
    DOC --- b & c & d & e
```

### M5 — Recherche et consultation

```mermaid
flowchart LR
    U["«acteur» Utilisateur authentifié"]
    subgraph M5["Module 5"]
        a(["Rechercher en plein texte — F-40"])
        b(["Filtrer par facettes — F-41"])
        c(["Prévisualiser un résultat"])
        d(["Gérer ses favoris — F-42 (C)"])
        e(["Consulter son historique — F-42 (C)"])
        f(["Recevoir des recommandations — F-42 (C)"])
    end
    U --- a & c & d & e & f
    b -. "«extend»" .-> a
```

### M6 — Versions et validation

```mermaid
flowchart LR
    EA["«acteur» Enseignant auteur"]
    VP["«acteur» Valideur"]
    AE["«acteur» Admin établissement"]
    HOR["«acteur sys.» Horloge"]
    subgraph M6["Module 6"]
        a(["Soumettre un document"])
        b(["Examiner et annoter"])
        c(["Valider et signer"])
        d(["Demander une révision"])
        e(["Rejeter avec motif"])
        f(["Consulter / comparer les versions — F-50"])
        g(["Restaurer une version — F-50"])
        h(["Configurer un circuit — F-51"])
        i(["Relancer un valideur en retard"])
        j(["Notifier — F-52"])
    end
    EA --- a & f & g
    VP --- b & c & d & e & f
    AE --- h
    HOR --- i
    a -. "«include»" .-> j
    c -. "«include»" .-> j
    d -. "«include»" .-> j
```

### M7 — Partage et diffusion

```mermaid
flowchart LR
    EA["«acteur» Enseignant auteur"]
    AE["«acteur» Admin établissement"]
    HOR["«acteur sys.» Horloge"]
    U["«acteur» Utilisateur"]
    subgraph M7["Module 7"]
        a(["Publier pour une classe, un groupe, une UE — F-60"])
        b(["Programmer une publication — F-60"])
        c(["Partager avec un collègue — F-61"])
        d(["Proposer à la bibliothèque ouverte — F-62 (S)"])
        e(["Choisir une licence"])
        f(["Signaler un contenu"])
        g(["Exporter SCORM / LTI — F-63 (C)"])
        h(["Définir la politique de partage"])
    end
    EA --- a & b & c & d & g
    AE --- a & h
    HOR --- b
    U --- f
    d -. "«include»" .-> e
```

### M8 — Sécurisation des évaluations

```mermaid
flowchart LR
    EA["«acteur» Enseignant auteur"]
    VP["«acteur» Valideur désigné"]
    AE["«acteur» Admin établissement"]
    HOR["«acteur sys.» Horloge"]
    subgraph M8["Module 8"]
        a(["Déposer un sujet dans l'espace confidentiel — F-70"])
        b(["Désigner les personnes autorisées"])
        c(["Consulter un sujet verrouillé (journalisé)"])
        d(["Télécharger avec filigrane nominatif — F-71 (S)"])
        e(["Fixer dates d'épreuve et de publication"])
        f(["Publier le sujet après l'épreuve"])
        g(["Publier le corrigé automatiquement — F-72 (S)"])
        h(["Consulter le journal d'accès"])
    end
    EA --- a & b & c & e
    VP --- c
    AE --- b & e & h
    HOR --- f & g
    d -. "«extend»" .-> c
```

### M9 — Archivage et statistiques

```mermaid
flowchart LR
    AE["«acteur» Admin établissement"]
    DOC["«acteur» Documentaliste"]
    EA["«acteur» Enseignant auteur"]
    VP["«acteur» Valideur"]
    subgraph M9["Module 9"]
        a(["Clôturer une année et archiver — F-80"])
        b(["Reconduire un document — F-80"])
        c(["Consulter les archives"])
        d(["Consulter le tableau de bord — F-81 (S)"])
        e(["Exporter un rapport d'activité — F-82 (S)"])
    end
    AE --- a & d & e
    DOC --- a & b & c
    EA --- b & c & d
    VP --- d & e
```

### M10 — Paiement et téléchargement payant

```mermaid
flowchart LR
    EA["«acteur» Enseignant auteur"]
    GF["«acteur» Gestionnaire financier"]
    ACH["«acteur» Acheteur (apprenant, parent, enseignant)"]
    PSP["«acteur ext.» Agrégateur de paiement"]
    subgraph M10["Module 10"]
        a(["Consentir à la vente — RG-21"])
        b(["Définir mode d'accès et prix — F-90, F-91"])
        c(["Composer un pack"])
        d(["Parcourir le catalogue, voir l'aperçu"])
        e(["Payer — F-92"])
        f(["Confirmer le paiement (notification)"])
        g(["Télécharger avec filigrane — F-95, F-97"])
        h(["Recevoir un reçu — F-96"])
        i(["Rembourser"])
        j(["Suivre les recettes, exporter — F-99"])
        k(["S'abonner — F-93 (C)"])
    end
    EA --- a
    GF --- b & c & i & j
    ACH --- d & e & g & h & k
    PSP --- f
    e -. "«include»" .-> f
    f -. "«include»" .-> h
```

### M11 — Correction des copies

```mermaid
flowchart LR
    EA["«acteur» Enseignant responsable"]
    COR["«acteur» Correcteur désigné"]
    ARB["«acteur» Arbitre / président de jury"]
    APP["«acteur» Apprenant"]
    SIA["«acteur ext.» Service IA"]
    SCO["«acteur ext.» Logiciel de scolarité"]
    subgraph M11["Module 11"]
        a(["Créer une session de correction — F-100"])
        b(["Déposer une copie — F-101"])
        c(["Numériser et découper un lot — F-101"])
        d(["Anonymiser — F-102"])
        e(["Répartir les copies — F-106 (S)"])
        f(["Corriger et annoter — F-103"])
        g(["Saisir les points — F-104"])
        h(["Obtenir une suggestion IA — F-112 (S)"])
        i(["Valider / rejeter la suggestion"])
        j(["Arbitrer un écart — F-106 (S)"])
        k(["Lever l'anonymat"])
        l(["Restituer — F-109"])
        m(["Demander une révision — F-110 (S)"])
        n(["Exporter / transmettre les notes — F-111"])
        o(["Analyser les similitudes — F-108 (S)"])
    end
    EA --- a & c & d & e & l & n
    COR --- f & g & h & i
    ARB --- j & k
    APP --- b & m
    SIA --- h & o
    SCO --- n
    h -. "«include»" .-> i
    f -. "«include»" .-> g
```

## 3. Fiches descriptives des cas d'utilisation critiques

### UC-01 — S'authentifier

| Rubrique | Contenu |
|---|---|
| Objectif | Accéder à la plateforme dans le contexte d'un établissement |
| Acteurs | Principal : tout utilisateur. Secondaires : passerelle SMS / e-mail, fournisseur SSO |
| Préconditions | Compte actif ; au moins une appartenance active |
| Postconditions | Jeton d'accès (10 min) et jeton de rafraîchissement émis ; connexion journalisée (`journal_connexion`) |
| Scénario nominal | 1. L'utilisateur saisit identifiant et mot de passe. 2. Le système vérifie le hachage Argon2 et l'état du compte. 3. Si le profil exige la 2FA, le système demande le code TOTP et le vérifie. 4. Le système émet les jetons. 5. Si l'utilisateur appartient à plusieurs établissements, il choisit l'établissement actif (le dernier utilisé est proposé). 6. Le tableau de bord du profil s'affiche. |
| Alternatifs | 1a. Connexion SSO (F-04). 3a. 2FA non encore activée pour un profil qui l'exige : parcours d'activation obligatoire avant tout accès. 5a. Une seule appartenance : sélection automatique. |
| Erreurs | E1. Identifiants invalides : message générique, compteur d'échecs ; après N échecs, temporisation croissante et `EvenementSecurite`. E2. Compte suspendu : message générique. E3. Code 2FA invalide : même traitement que E1. |
| Règles | RG-04, RG-40, RP-01 |

### UC-02 — Soumettre un document à validation

| Rubrique | Contenu |
|---|---|
| Objectif | Engager la validation pédagogique d'un document |
| Acteurs | Principal : enseignant auteur. Secondaire : valideur (notifié) |
| Préconditions | Document en statut Brouillon ; l'utilisateur en est auteur ; un circuit actif existe pour (établissement, type de document) |
| Postconditions | Version figée (immuable) ; statut Soumis ; historique enregistré ; valideurs de la première étape notifiés ; échéance calculée |
| Scénario nominal | 1. L'auteur demande la soumission. 2. Le système vérifie les 14 métadonnées obligatoires et la cohérence des rattachements. 3. Le système fige la version courante (empreinte SHA-256). 4. Il crée l'instance de validation à l'étape 1 et calcule l'échéance. 5. Il passe le document en Soumis, notifie les valideurs, confirme à l'auteur. |
| Alternatifs | 1a. Document personnel non diffusé : la soumission n'est pas proposée (circuit désactivé, RG-14). |
| Erreurs | E1. Métadonnée manquante : refus, liste des champs. E2. Aucun circuit configuré : refus, message à l'AE. E3. Version modifiée entre-temps par un co-auteur (verrou optimiste) : refus, rechargement. |
| Règles | RG-06, RG-08, RP-03 |

### UC-03 — Valider un document

| Rubrique | Contenu |
|---|---|
| Objectif | Rendre une décision pédagogique motivée |
| Acteurs | Principal : valideur désigné. Secondaire : auteur |
| Préconditions | Document Soumis ; le valideur est désigné pour l'étape courante ; 2FA active |
| Postconditions | Décision enregistrée et signée ; statut mis à jour ; auteur notifié |
| Scénario nominal | 1. Le valideur ouvre le document (version figée). 2. Il annote et commente. 3. Il choisit « Valider ». 4. Le système demande une confirmation forte (code 2FA). 5. Il calcule la signature : empreinte de la version + identité + horodatage serveur. 6. S'il reste une étape, il passe à l'étape suivante ; sinon statut Validé (ou Verrouillé si sujet d'examen). 7. Notification à l'auteur. |
| Alternatifs | 3a. « À réviser » : commentaire obligatoire ; statut À réviser ; l'auteur repasse en Brouillon pour corriger. 3b. « Rejeter » : motif obligatoire ; document rendu à l'auteur, historique conservé. |
| Erreurs | E1. Valideur non désigné : 403 + `EvenementSecurite`. E2. Décision déjà rendue par un autre valideur de la même étape : refus. |
| Règles | RG-09, RG-10, RG-11, RG-15 |

### UC-04 — Publier un document

| Rubrique | Contenu |
|---|---|
| Objectif | Rendre un document validé visible à une cible |
| Acteurs | Principal : enseignant auteur ou AE. Secondaire : horloge |
| Préconditions | Document Validé (ou Verrouillé dont la date d'épreuve est passée) ; l'auteur est affecté à la cible ; licence renseignée |
| Postconditions | Publication créée (immédiate ou programmée) ; ACL de l'index mises à jour ; destinataires notifiés |
| Scénario nominal | 1. L'auteur choisit la cible (classe, groupe, UE/EC), le caractère obligatoire, la date. 2. Le système vérifie statut, affectation, licence. 3. Il enregistre la publication. 4. À la date, le statut passe à Publié, l'outbox déclenche l'indexation, les destinataires sont notifiés. |
| Alternatifs | 1a. Date future : publication programmée, annulable jusqu'à l'échéance. |
| Erreurs | E1. Document non validé : refus (test de recette obligatoire). E2. Cible hors affectation : refus. |
| Règles | RG-12, RG-14, RG-17, RG-19 |

### UC-05 — Sécuriser un sujet d'examen

| Rubrique | Contenu |
|---|---|
| Objectif | Protéger un sujet et son corrigé jusqu'à l'épreuve |
| Acteurs | Principal : enseignant auteur. Secondaires : valideur désigné, AE, horloge |
| Préconditions | Document de type « sujet d'examen » ou « corrigé » |
| Postconditions | Fichiers chiffrés ; liste d'accès nominative ; statut Verrouillé après validation ; aucun index de contenu ; publication programmée |
| Scénario nominal | 1. L'auteur crée le sujet : le système le classe automatiquement « confidentiel ». 2. Le fichier est chiffré au repos (clé par fichier). 3. L'auteur et l'AE désignent les personnes autorisées. 4. Après validation, le système passe le document en Verrouillé. 5. Chaque consultation est journalisée, servie en aperçu filigrané, sans téléchargement (F-71). 6. À la date d'épreuve + délai, le système publie le sujet ; à la date fixée, le corrigé (F-72). |
| Erreurs | E1. Tentative d'accès d'une personne non désignée (y compris AP) : refus + `EvenementSecurite` + alerte à l'AE. E2. Tentative de mise en vente : refus (RG-22). |
| Règles | RG-03, RG-11, RG-18, RG-22, RP-02, RP-04, RP-05 |

### UC-06 — Acheter une ressource pédagogique

| Rubrique | Contenu |
|---|---|
| Objectif | Obtenir un droit de téléchargement sur une ressource payante |
| Acteurs | Principal : acheteur. Secondaire : agrégateur de paiement |
| Préconditions | Ressource au catalogue avec tarif actif ; consentement de l'auteur ; ressource non obligatoire pour l'acheteur |
| Postconditions | Commande en attente de paiement ; transaction initiée chez l'agrégateur ; **aucun droit tant que le paiement n'est pas confirmé** |
| Scénario nominal | 1. L'acheteur consulte l'aperçu gratuit. 2. Il ajoute au panier, valide la commande (prix figé dans la ligne). 3. Il choisit le moyen (Wave, Orange Money, Free Money, carte). 4. Le système crée la transaction avec une clé d'idempotence et redirige vers l'agrégateur. 5. L'acheteur paie chez l'agrégateur. 6. Retour sur la plateforme : page « paiement en cours de vérification ». |
| Alternatifs | 1a. La ressource est obligatoire pour sa classe : elle est déjà gratuite, l'achat n'est pas proposé (RG-19). |
| Erreurs | E1. Paiement abandonné ou échoué : commande annulée après délai ; aucun accès. E2. Double clic : la clé d'idempotence empêche une seconde transaction. |
| Règles | RG-19, RG-21, RG-22, RG-23, RG-25, RP-06 |

### UC-07 — Confirmer un paiement

| Rubrique | Contenu |
|---|---|
| Objectif | Débloquer l'accès uniquement après paiement effectif |
| Acteurs | Principal : agrégateur (notification). Secondaire : acheteur |
| Préconditions | Transaction au statut « initiée » |
| Postconditions | Transaction confirmée ; droit de téléchargement créé (nombre et durée paramétrables) ; reçu émis ; tout journalisé |
| Scénario nominal | 1. L'agrégateur appelle le webhook. 2. Le système authentifie la notification (signature / secret). 3. Il recherche la transaction par référence externe (contrainte d'unicité). 4. Il **revérifie le statut par appel serveur à serveur** auprès de l'agrégateur. 5. Il compare montant et devise attendus. 6. Dans une transaction MariaDB : statut confirmé, droit créé, reçu numéroté. 7. Il répond 200 à l'agrégateur ; notification à l'acheteur. |
| Alternatifs | 1a. Aucune notification reçue : une tâche interroge l'agrégateur périodiquement (rapprochement). |
| Erreurs | E1. Signature invalide : 401 + `EvenementSecurite`. E2. Notification déjà traitée : réponse 200 sans retraitement (idempotence). E3. Montant différent : transaction en anomalie, aucun accès, alerte au GF. E4. Agrégateur injoignable : la notification est mise en file et réessayée. |
| Règles | RG-23, RG-26, RG-28, RP-06, RP-07 |

### UC-08 — Déposer une copie

| Rubrique | Contenu |
|---|---|
| Objectif | Remettre sa production pour une évaluation |
| Acteurs | Principal : apprenant |
| Préconditions | Session ouverte au dépôt ; apprenant rattaché à la cible de l'évaluation ; date limite non dépassée |
| Postconditions | Copie enregistrée (original immuable, SHA-256) ; numéro d'anonymat attribué ; accusé de réception horodaté |
| Scénario nominal | 1. L'apprenant joint ses fichiers (PDF, photos, code). 2. Le système contrôle format, taille, antivirus. 3. Les photos sont assemblées en un PDF. 4. Il attribue un numéro d'anonymat aléatoire. 5. Il délivre un accusé de réception (date, empreinte). |
| Alternatifs | 1a. Hors ligne : la copie est mise en file et envoyée au retour du réseau, avec l'heure de dépôt locale **et** l'heure de réception serveur (l'établissement décide laquelle fait foi, AMB-16). 1b. Nouveau dépôt avant la date limite : nouvelle version, la dernière fait foi. |
| Erreurs | E1. Date limite dépassée : refus (ou acceptation marquée « en retard » selon paramètre). E2. Fichier infecté : rejet, message explicite. |
| Règles | RG-36, RP-09 |

### UC-09 — Corriger une copie

| Rubrique | Contenu |
|---|---|
| Objectif | Évaluer une copie selon le barème |
| Acteurs | Principal : correcteur désigné |
| Préconditions | Copie affectée au correcteur ; session en correction ; note non verrouillée |
| Postconditions | Annotations enregistrées séparément ; points par question ; note calculée ; historique des modifications |
| Scénario nominal | 1. Le correcteur ouvre la copie : seul le numéro d'anonymat est visible. 2. Il annote (surlignage, commentaires, symboles, stylet, commentaires types). 3. Il saisit les points de chaque question. 4. Le système refuse toute valeur hors de [0 ; maximum]. 5. Il calcule le total. 6. Sauvegarde automatique. 7. Le correcteur marque la copie « corrigée ». |
| Alternatifs | 3a. Primaire : niveau de maîtrise par compétence au lieu de points. 3b. Suggestion IA (UC-10). |
| Erreurs | E1. Copie non affectée : 403. E2. Note verrouillée : refus, demande d'autorisation formelle. |
| Règles | RG-29, RG-30, RG-31, RP-08, RP-09 |

### UC-10 — Valider une proposition de note de l'IA

| Rubrique | Contenu |
|---|---|
| Objectif | Garder la décision humaine sur toute note ou commentaire suggéré |
| Acteurs | Principal : correcteur. Secondaire : service d'IA |
| Préconditions | Établissement ayant activé l'IA ; service configuré ; copie anonymisée |
| Postconditions | Proposition acceptée, modifiée ou rejetée ; `ValidationHumaine` journalisée ; seule l'acceptation (ou la modification) crée des points |
| Scénario nominal | 1. Le correcteur demande une suggestion. 2. Le système transmet la copie anonymisée, le corrigé et le barème au service autorisé. 3. Il enregistre la proposition (modèle, version, horodatage) et l'affiche dans un panneau distinct, avec ses limites. 4. Le correcteur accepte, modifie ou rejette chaque élément. 5. Le système enregistre la décision et, le cas échéant, les points. |
| Erreurs | E1. Service non configuré ou indisponible : message explicite, aucune valeur inventée (RP-11). E2. Proposition supérieure au barème : affichée tronquée et signalée. |
| Règles | RG-33, RG-35, RP-11 |

### UC-11 — Restituer les résultats

| Rubrique | Contenu |
|---|---|
| Objectif | Rendre copies annotées, notes et corrigé aux apprenants |
| Acteurs | Principal : enseignant responsable. Secondaires : horloge, logiciel de scolarité |
| Préconditions | Toutes les copies corrigées ; arbitrages clos ; délibération enregistrée si requise |
| Postconditions | Notes verrouillées ; copies annotées générées ; restitution visible à la date fixée ; export disponible |
| Scénario nominal | 1. L'enseignant fixe la date de restitution. 2. Le système génère les copies annotées (original + calque). 3. À la date, chaque apprenant voit sa copie, sa note, le corrigé. 4. Les notes sont exportées (Excel/CSV) ou transmises par API. 5. La fenêtre de demande de révision s'ouvre (F-110). |
| Erreurs | E1. Copies non corrigées : restitution bloquée avec la liste. |
| Règles | RG-30, RG-36, RG-38, RG-39 |
