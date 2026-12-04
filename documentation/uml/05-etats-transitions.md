# UML 05 — Diagrammes d'états-transitions

## 1. Document (7 statuts du CDC §5)

```mermaid
stateDiagram-v2
    [*] --> Brouillon : créer / importer / reconduire
    Brouillon --> Soumis : soumettre [métadonnées complètes, circuit actif] / figer la version
    Soumis --> Soumis : valider étape n [étape suivante existe]
    Soumis --> A_reviser : demander révision [commentaire obligatoire]
    Soumis --> Brouillon : rejeter [motif obligatoire]
    A_reviser --> Brouillon : l'auteur reprend (nouvelle version)
    Soumis --> Valide : valider dernière étape [type non sensible] / signer
    Soumis --> Verrouille : valider dernière étape [sujet ou corrigé] / signer, chiffrer
    Valide --> Publie : publier [licence, cible autorisée] ou date programmée atteinte
    Verrouille --> Publie : date d'épreuve passée [autorisation configurée]
    Valide --> Brouillon : modifier / nouvelle version (RP-03)
    Publie --> Brouillon : nouvelle version (la version publiée reste visible jusqu'à revalidation)
    Publie --> Archive : clôture d'année
    Valide --> Archive : clôture d'année
    Archive --> [*]
    note right of Brouillon
        Seul statut où le contenu est modifiable.
        Document personnel : reste en Brouillon,
        jamais publiable (RG-14).
    end note
    note right of Archive
        Lecture seule. La reconduction crée
        un NOUVEAU document en Brouillon.
    end note
```

## 2. Copie

```mermaid
stateDiagram-v2
    [*] --> Attendue : session ouverte
    Attendue --> Deposee : dépôt en ligne / import / découpage validé
    Attendue --> Absente : date limite dépassée sans dépôt
    Deposee --> Deposee : nouveau dépôt avant la date limite
    Deposee --> Anonymisee : anonymisation [session anonyme]
    Deposee --> Affectee : répartition [session non anonyme]
    Anonymisee --> Affectee : répartition
    Affectee --> En_correction : ouverture par le correcteur
    En_correction --> Corrigee : terminer [tous les points saisis]
    Corrigee --> En_arbitrage : écart > seuil [double correction]
    En_arbitrage --> Corrigee : décision de l'arbitre
    Corrigee --> Verrouillee : délibération enregistrée
    Verrouillee --> Restituee : date de restitution atteinte
    Restituee --> En_revision : demande de révision [dans le délai]
    En_revision --> Restituee : refus motivé
    En_revision --> Verrouillee : modification [autorisation formelle]
    Restituee --> Archivee : fin de la durée de conservation active
    Archivee --> [*] : suppression à l'échéance légale
```

## 3. Transaction de paiement

```mermaid
stateDiagram-v2
    [*] --> Initiee : créer [clé d'idempotence]
    Initiee --> En_attente : redirection vers l'agrégateur
    En_attente --> Confirmee : notification authentifiée ET statut revérifié ET montant conforme
    En_attente --> Echouee : refus / annulation / expiration
    En_attente --> Anomalie : montant ou devise incohérents
    Confirmee --> Remboursee_partiellement : remboursement partiel exécuté
    Confirmee --> Remboursee : remboursement total exécuté
    Remboursee_partiellement --> Remboursee
    Echouee --> [*]
    Remboursee --> [*]
    Anomalie --> Confirmee : régularisation par le GF (journalisée)
    Anomalie --> Echouee
    note right of Confirmee
        Seul état qui crée un droit
        de téléchargement (RG-23).
    end note
```

## 4. Commande

```mermaid
stateDiagram-v2
    [*] --> Panier
    Panier --> En_attente_paiement : valider (prix figés)
    En_attente_paiement --> Payee : transaction confirmée
    En_attente_paiement --> Annulee : échec ou délai dépassé
    Payee --> Remboursee : remboursement total
    Annulee --> [*]
    Payee --> [*]
```

## 5. Session de correction

```mermaid
stateDiagram-v2
    [*] --> Preparation : créer (barème lié)
    Preparation --> Collecte : ouvrir le dépôt / importer
    Collecte --> Correction : clore la collecte
    Correction --> Arbitrage : écarts à traiter
    Arbitrage --> Correction
    Correction --> Deliberation : toutes copies corrigées
    Deliberation --> Restitution : délibération enregistrée / verrouiller les notes
    Restitution --> Revision : fenêtre de révision ouverte
    Revision --> Close : délai écoulé
    Close --> Archivee : clôture d'année
    Archivee --> [*]
```

## 6. Proposition de l'IA

```mermaid
stateDiagram-v2
    [*] --> Demandee
    Demandee --> Non_disponible : service non configuré ou non autorisé
    Demandee --> Proposee : traitement réussi (anonymisé)
    Demandee --> Echec : erreur du fournisseur
    Proposee --> Acceptee : validation humaine
    Proposee --> Modifiee : validation humaine avec correction
    Proposee --> Rejetee : validation humaine
    Acceptee --> [*]
    Modifiee --> [*]
    Rejetee --> [*]
    Non_disponible --> [*]
    Echec --> [*]
    note right of Proposee
        Aucun effet sur la note
        tant qu'elle est dans cet état (RG-33).
    end note
```

## 7. Note

```mermaid
stateDiagram-v2
    [*] --> Provisoire : premier point saisi
    Provisoire --> Provisoire : modification (historisée)
    Provisoire --> Definitive_non_verrouillee : copie corrigée / arbitrée
    Definitive_non_verrouillee --> Verrouillee : délibération
    Verrouillee --> Deverrouillee_temporairement : autorisation du président de jury ou du chef d'établissement
    Deverrouillee_temporairement --> Verrouillee : modification enregistrée et tracée
```
