# 06 — Matrice des rôles et permissions

> Livrable 8. Profils du CDC §2 complétés par les droits détaillés du PM §5.
>
> **Légende** : **✔** autorisé dans le périmètre de rattachement · **◐** autorisé sous condition (numéro de note) · **—** interdit.
> **Profils** : **AP** administrateur plateforme · **AE** administrateur d'établissement · **VP** valideur pédagogique · **EA** enseignant auteur · **CA** co-auteur · **APP** apprenant · **PAR** parent/tuteur · **DOC** documentaliste/archiviste · **GF** gestionnaire financier.
>
> Toutes les permissions sont évaluées côté serveur par le moteur d'autorisation (architecture §5). Un utilisateur cumule les droits de tous ses rôles (RG-01), chacun dans son propre périmètre.

## 1. Rôles globaux et rôles contextuels

| Type | Rôles | Attribution | Portée |
|---|---|---|---|
| **Profils** (9, CDC §2) | AP, AE, VP, EA, CA, APP, PAR, DOC, GF | `AffectationRole` (utilisateur, rôle, établissement, type de périmètre, périmètre) | Établissement, département, filière, classe, discipline, UE/EC |
| **Rôles contextuels** [PROP] | Auteur/co-auteur *d'un document*, valideur *désigné d'une étape*, correcteur *d'une session*, arbitre, président de jury *d'une session* | Droit sur un objet précis | L'objet uniquement |

Le profil CA du CDC est porté par un **droit contextuel** : on est co-auteur *d'un* document, pas de tous. Un enseignant peut être EA sur ses documents et CA sur ceux d'un collègue. Le profil « co-auteur » reste disponible pour un intervenant qui n'est pas enseignant de l'établissement (ex. inspecteur co-rédacteur).

## 2. Module 1 — Utilisateurs et structures

| Action | AP | AE | VP | EA | CA | APP | PAR | DOC | GF |
|---|---|---|---|---|---|---|---|---|---|
| Créer / modifier un établissement | ✔ | ◐¹ | — | — | — | — | — | — | — |
| Gérer pays, régions, types, référentiels nationaux | ✔ | — | — | — | — | — | — | — | — |
| Gérer structures (cycles, classes, filières, UE/EC…) | — | ✔ | — | — | — | — | — | — | — |
| Gérer disciplines, chapitres, compétences locales | — | ✔ | ◐² | — | — | — | — | ✔ | — |
| Gérer années scolaires / universitaires | — | ✔ | — | — | — | — | — | — | — |
| Créer des comptes / importer CSV-Excel | ◐³ | ✔ | — | — | — | — | — | — | — |
| Attribuer des rôles | ◐³ | ✔ | — | — | — | — | — | — | — |
| Affecter des enseignants, rattacher apprenants et parents | — | ✔ | — | — | — | — | — | — | — |
| Gérer les consentements d'un mineur rattaché | — | ◐⁴ | — | — | — | — | ✔ | — | — |
| Paramétrer l'établissement (logo, entête, politiques) | — | ✔ | — | — | — | — | — | — | — |
| Consulter les journaux techniques | ✔ | — | — | — | — | — | — | — | — |
| Consulter le journal d'audit de l'établissement | — | ✔ | — | — | — | — | — | — | — |
| Gérer les sauvegardes | ✔ | — | — | — | — | — | — | — | — |

## 3. Modules 2 à 7 et 9 — Chaîne documentaire

| Action | AP | AE | VP | EA | CA | APP | PAR | DOC | GF |
|---|---|---|---|---|---|---|---|---|---|
| Gérer les modèles de documents | ◐⁵ | ✔ | — | — | — | — | — | — | — |
| Créer un document, importer des fichiers | — | — | — | ✔ | — | — | — | — | — |
| Modifier un brouillon | — | — | — | ◐⁶ | ◐⁶ | — | — | — | — |
| Commenter un document | — | — | ✔ | ◐⁶ | ◐⁶ | — | — | — | — |
| Soumettre pour validation | — | — | — | ◐⁶ | — | — | — | — | — |
| Valider / demander révision / rejeter | — | — | ◐⁷ | — | — | — | — | — | — |
| Configurer les circuits de validation | — | ✔ | — | — | — | — | — | — | — |
| Consulter, comparer, restaurer des versions | — | — | ◐⁷ | ◐⁶ | ◐⁶ | — | — | ✔ | — |
| Publier un document validé pour une cible | — | ◐⁸ | — | ◐⁸ | — | — | — | — | — |
| Partager avec des collègues | — | — | — | ◐⁶ | — | — | — | — | — |
| Proposer à la bibliothèque ouverte | — | ✔ | — | ◐⁶ | — | — | — | — | — |
| Signaler un contenu non conforme | — | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | — |
| Consulter / télécharger un document publié | — | ✔ | ✔ | ◐⁹ | ◐⁹ | ◐⁹ | ◐¹⁰ | ✔ | — |
| Rechercher | — | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ◐¹¹ |
| Classer, indexer, gérer les métadonnées et taxonomies | — | — | — | ◐⁶ | — | — | — | ✔ | — |
| Archiver, clôturer une année | — | ✔ | — | — | — | — | — | ✔ | — |
| Reconduire un document | — | — | — | ◐⁶ | — | — | — | ◐¹² | — |
| Consulter les archives | — | ✔ | ✔ | ◐⁶ | — | — | — | ✔ | — |
| Tableau de bord pédagogique de l'établissement | — | ✔ | ◐² | — | — | — | — | ✔ | — |

## 4. Module 8 — Espace confidentiel des évaluations

| Action | AP | AE | VP | EA | CA | APP | PAR | DOC | GF |
|---|---|---|---|---|---|---|---|---|---|
| Voir le contenu d'un sujet / corrigé non publié | **—** | **—**¹³ | ◐⁷ | ◐⁶ | ◐⁶ | — | — | — | — |
| Désigner les personnes autorisées | — | ◐¹³ | — | ◐⁶ | — | — | — | — | — |
| Fixer les dates d'épreuve et de publication | — | ✔ | — | ◐⁶ | — | — | — | — | — |
| Consulter le journal d'accès d'un sujet | — | ✔ | ◐⁷ | ◐⁶ | — | — | — | — | — |
| Voir un sujet après publication | — | ✔ | ✔ | ✔ | ✔ | ◐⁹ | ◐¹⁰ | ✔ | — |

## 5. Module 10 — Paiement

| Action | AP | AE | VP | EA | CA | APP | PAR | DOC | GF |
|---|---|---|---|---|---|---|---|---|---|
| Consentir à la vente de son document | — | — | — | ◐⁶ | — | — | — | — | — |
| Fixer prix, packs, modes d'accès | — | ✔ | — | — | — | — | — | — | ✔ |
| Acheter une ressource facultative | — | — | — | ✔ | — | ◐¹⁴ | ✔ | — | — |
| Consulter son historique d'achats et ses reçus | — | — | — | ✔ | — | ✔ | ✔ | — | — |
| Suivre transactions, recettes, tableau de bord financier | — | ✔ | — | — | — | — | — | — | ✔ |
| Initier / valider un remboursement | — | ◐¹⁵ | — | — | — | — | — | — | ✔ |
| Exporter les données comptables | — | ✔ | — | — | — | — | — | — | ✔ |
| Configurer les prestataires de paiement | ✔ | — | — | — | — | — | — | — | — |

## 6. Module 11 — Correction des copies

| Action | AP | AE | VP | EA | CA | APP | PAR | DOC | GF |
|---|---|---|---|---|---|---|---|---|---|
| Créer une session, définir le barème | — | — | — | ◐⁸ | — | — | — | — | — |
| Désigner correcteurs, arbitre, président de jury | — | ✔ | — | ◐¹⁶ | — | — | — | — | — |
| Déposer sa copie | — | — | — | — | — | ◐⁹ | — | — | — |
| Importer / numériser / découper les copies | — | — | — | ◐¹⁶ | — | — | — | — | — |
| Corriger, annoter, saisir les points | — | — | — | ◐¹⁷ | — | — | — | — | — |
| Accepter / modifier / rejeter une proposition IA | — | — | — | ◐¹⁷ | — | — | — | — | — |
| Arbitrer un écart | — | — | — | ◐¹⁸ | — | — | — | — | — |
| Lever l'anonymat | — | ◐¹⁸ | — | ◐¹⁸ | — | — | — | — | — |
| Déverrouiller une note après délibération | — | ◐¹⁹ | — | ◐¹⁹ | — | — | — | — | — |
| Consulter sa copie corrigée et sa note | — | — | — | — | — | ◐⁹ | ◐²⁰ | — | — |
| Demander une révision de note | — | — | — | — | — | ◐⁹ | — | — | — |
| Exporter / transmettre les notes | — | ✔ | — | ◐¹⁶ | — | — | — | — | — |

## 7. Notes

1. L'AE modifie les paramètres de **son** établissement ; la création d'un établissement relève de l'AP.
2. Dans son périmètre de validation (ex. chef de département pour son département).
3. L'AP crée le premier AE d'un établissement ; il n'administre pas ensuite les comptes de l'établissement.
4. L'AE peut enregistrer un consentement papier recueilli, avec pièce justificative.
5. Modèles nationaux proposés à tous les établissements.
6. Uniquement sur ses propres documents (auteur) ou ceux qui lui sont partagés avec le droit requis (co-auteur).
7. Uniquement pour les documents des étapes où il est valideur désigné.
8. Uniquement pour les classes, disciplines, UE/EC où il est affecté (F-05). L'AE peut publier pour toute cible de l'établissement.
9. Uniquement les ressources publiées pour ses classes/UE/groupes, ou achetées.
10. Uniquement les ressources publiées pour les enfants rattachés.
11. Recherche limitée au catalogue (pas au contenu pédagogique interne).
12. Le documentaliste reconduit « selon les autorisations accordées » [PM §5.8] : paramètre de l'établissement.
13. **Règle RP-02** : ni l'AP ni l'AE n'accèdent au contenu par leur seul rôle. L'AE peut **désigner** les personnes autorisées (sans se désigner lui-même sauf s'il est valideur ou auteur), et voir les métadonnées et le journal.
14. Un apprenant mineur n'achète pas lui-même par défaut : AMB-11.
15. L'AE valide les remboursements au-delà d'un seuil paramétrable [PROP].
16. Responsable de la session (enseignant qui l'a créée) ou AE.
17. Uniquement les copies qui lui sont affectées dans une session où il est correcteur désigné (RG-29).
18. Arbitre désigné ; levée d'anonymat : président de jury ou AE, après délibération (AMB-02, AMB-03).
19. Accord formel du président du jury ou du chef d'établissement (RG-30) ; la modification elle-même est faite par le correcteur et tracée.
20. Si l'établissement autorise l'accès des parents aux résultats (AMB-12).

## 8. Exigences d'authentification par profil

| Profil | 2FA | Durée de session inactive [PROP] |
|---|---|---|
| AP, AE, VP, GF | **Obligatoire** (RG-40) | 30 min |
| EA, CA, DOC | Recommandée, imposable par l'établissement | 8 h (rafraîchissement) |
| APP, PAR | Facultative | 30 jours sur appareil de confiance |
