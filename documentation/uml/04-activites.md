# UML 04 — Diagrammes d'activités

> Représentés en organigrammes Mermaid ; les couloirs (partitions UML) sont des sous-graphes.

## 1. Circuit de validation d'un document

```mermaid
flowchart TB
    subgraph AUT["Auteur"]
        A1([Début]) --> A2[Créer ou importer]
        A2 --> A3[Renseigner métadonnées et rattachements]
        A3 --> A4{Document personnel non diffusé ?}
        A4 -- oui --> A5([Fin — circuit désactivé])
        A4 -- non --> A6[Soumettre]
        A9[Corriger selon les commentaires] --> A6
    end
    subgraph SYS["Système"]
        S1{Métadonnées complètes ?}
        S2[Figer la version, calculer l'empreinte]
        S3[Créer la validation de l'étape n, notifier]
        S4{Autre étape ?}
        S5{Type sensible ?}
        S6[Statut Verrouillé]
        S7[Statut Validé]
        S8[Relancer à l'échéance]
    end
    subgraph VAL["Valideur désigné"]
        V1[Examiner, annoter]
        V2{Décision}
        V3[Signer avec confirmation 2FA]
    end
    A6 --> S1
    S1 -- non --> A3
    S1 -- oui --> S2 --> S3 --> V1
    S3 -.-> S8 -.-> V1
    V1 --> V2
    V2 -- "à réviser / rejet (commentaire obligatoire)" --> A9
    V2 -- valider --> V3 --> S4
    S4 -- oui --> S3
    S4 -- non --> S5
    S5 -- oui --> S6 --> F1([Vers la sécurisation du sujet])
    S5 -- non --> S7 --> F2([Prêt à publier])
```

## 2. Cycle d'une session de correction

```mermaid
flowchart TB
    B([Début]) --> C1[Créer la session : évaluation, barème, paramètres]
    C1 --> C2{Mode de collecte}
    C2 -- en ligne --> D1[Ouvrir le dépôt jusqu'à la date limite]
    C2 -- papier --> D2[Générer les pages de garde à code QR]
    D2 --> D3[Numériser le lot]
    D3 --> D4[Découper automatiquement par code QR]
    D4 --> D5{Découpage vérifié ?}
    D5 -- non --> D6[Corriger manuellement le découpage] --> D5
    D5 -- oui --> E1
    D1 --> E1[Anonymiser les copies]
    E1 --> E2[Répartir entre correcteurs]
    E2 --> F1[Corriger : annoter, saisir les points]
    F1 --> F2{Suggestion IA demandée ?}
    F2 -- oui --> F3[Examiner, accepter, modifier ou rejeter] --> F4
    F2 -- non --> F4{Double correction ?}
    F4 -- non --> G1
    F4 -- oui --> F5{Écart supérieur au seuil ?}
    F5 -- oui --> F6[Arbitrage] --> G1
    F5 -- non --> F7[Moyenne ou règle de l'établissement] --> G1
    G1{Toutes les copies corrigées ?}
    G1 -- non --> F1
    G1 -- oui --> H1[Délibération — système de scolarité]
    H1 --> H2[Verrouiller les notes, lever l'anonymat]
    H2 --> H3[Générer les copies annotées]
    H3 --> H4[Restituer à la date fixée]
    H4 --> H5[Exporter / transmettre les notes]
    H5 --> H6{Demande de révision dans le délai ?}
    H6 -- oui --> H7[Instruire ; si modification : autorisation formelle] --> H6
    H6 -- non --> Z([Fin — conservation selon la durée légale])
```

## 3. Achat et téléchargement payant

```mermaid
flowchart TB
    B([Début]) --> P1{Ressource obligatoire pour l'utilisateur ?}
    P1 -- oui --> P2([Accès gratuit direct])
    P1 -- non --> P3[Consulter l'aperçu gratuit]
    P3 --> P4[Ajouter au panier, valider la commande]
    P4 --> P5[Choisir le moyen de paiement]
    P5 --> P6[Payer chez l'agrégateur]
    P6 --> P7{Notification authentifiée et statut revérifié ?}
    P7 -- non / en attente --> P8[Aucun accès ; rapprochement périodique]
    P8 --> P7
    P7 -- échec --> P9([Commande annulée])
    P7 -- confirmé --> P10[Créer le droit de téléchargement, émettre le reçu]
    P10 --> P11[Télécharger : PDF filigrané au nom de l'acheteur]
    P11 --> P12{Quota ou durée épuisés ?}
    P12 -- non --> P11
    P12 -- oui --> Z([Fin])
    P11 -.-> R1{Fichier défectueux ou double débit ?}
    R1 -- oui --> R2[Demande de remboursement → validation GF → exécution via l'agrégateur]
```

## 4. Clôture d'année et reconduction

```mermaid
flowchart LR
    A([Fin d'année]) --> B[AE ou documentaliste lance la clôture]
    B --> C[Contrôles : sessions de correction ouvertes ? validations en cours ?]
    C --> D{Bloquants ?}
    D -- oui --> E[Liste des éléments à traiter] --> C
    D -- non --> F[Documents publiés → Archivés, lecture seule]
    F --> G[Année marquée clôturée]
    G --> H[Enseignant choisit les documents à reconduire]
    H --> I[Nouveau document en Brouillon dans l'année N+1, lié à l'original]
    I --> J{Paramètre : revalidation complète ?}
    J -- oui --> K[Circuit normal]
    J -- non --> L[Circuit allégé : une étape]
```
