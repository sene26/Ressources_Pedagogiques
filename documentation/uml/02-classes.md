# UML 02 — Diagrammes de classes

> Les noms de classes suivent la liste du PM §9, affinée : entités fusionnées ou renommées sont justifiées dans `documentation/database/07-modele-donnees.md` §1. Toutes les classes « locales » portent implicitement `etablissement: Etablissement` (héritage de `TenantScopedModel`) ; ce lien n'est pas redessiné partout pour la lisibilité. Les identifiants techniques sont des entiers (BIGINT) en interne et des UUID exposés par l'API.

## 1. Diagramme de classes global (vue par domaine)

```mermaid
classDiagram
    direction LR
    class Etablissement
    class Utilisateur
    class AppartenanceEtablissement
    class AffectationRole
    class Role
    class AnneeAcademique
    class StructurePedagogique
    class Discipline
    class Chapitre
    class Competence
    class Document
    class VersionDocument
    class Fichier
    class ModeleDocument
    class Workflow
    class Validation
    class Publication
    class Partage
    class Evaluation
    class Bareme
    class SessionCorrection
    class Copie
    class Note
    class Tarif
    class Commande
    class Transaction
    class DroitTelechargement
    class TraitementIA
    class PropositionIA
    class JournalAudit

    Utilisateur "1" -- "0..*" AppartenanceEtablissement
    Etablissement "1" -- "0..*" AppartenanceEtablissement
    AppartenanceEtablissement "1" -- "0..*" AffectationRole
    Role "1" -- "0..*" AffectationRole
    Etablissement "1" -- "0..*" StructurePedagogique
    Etablissement "1" -- "0..*" AnneeAcademique
    Discipline "1" -- "0..*" Chapitre
    Chapitre "0..*" -- "0..*" Competence
    Document "1" *-- "1..*" VersionDocument
    VersionDocument "0..*" -- "0..*" Fichier
    ModeleDocument "0..1" -- "0..*" Document
    Document "0..*" -- "1..*" Chapitre
    Document "1" -- "0..*" Validation
    Workflow "1" -- "0..*" Validation
    Document "1" -- "0..*" Publication
    Document "1" -- "0..*" Partage
    Evaluation "1" -- "0..1" Document : sujet
    Evaluation "1" -- "1" Bareme
    Evaluation "1" -- "0..*" SessionCorrection
    SessionCorrection "1" *-- "0..*" Copie
    Copie "1" -- "0..1" Note
    Document "1" -- "0..*" Tarif
    Commande "1" -- "0..*" Transaction
    Commande "1" -- "0..*" DroitTelechargement
    TraitementIA "1" -- "0..*" PropositionIA
    PropositionIA "0..*" -- "0..1" Copie
    Utilisateur "1" -- "0..*" JournalAudit
```

## 2. Structures institutionnelles et référentiels

```mermaid
classDiagram
    direction TB
    class Pays {
        +code_iso: char2
        +nom: str
        +devise: char3
    }
    class Region {
        +nom: str
    }
    class TypeEtablissement {
        +code: str
        +libelle: str
        +ordre: ENSEIGNEMENT
    }
    class Etablissement {
        +uuid: uuid
        +nom: str
        +sigle: str
        +logo: Fichier
        +langue_defaut: str
        +fuseau_horaire: str
        +actif: bool
    }
    class ParametreInstitutionnel {
        +cle: str
        +valeur: json
    }
    class AnneeAcademique {
        +libelle: str
        +date_debut: date
        +date_fin: date
        +statut: OUVERTE|CLOTUREE
    }
    class ReferentielPedagogique {
        +nom: str
        +portee: NATIONAL|LOCAL
        +version: str
    }
    class Cycle {
        +code: str
        +libelle: str
    }
    class Niveau {
        +code: str
        +libelle: str
        +rang: int
    }
    class Serie {
        +code: str
    }
    class Classe {
        +libelle: str
        +effectif_prevu: int
    }
    class Departement {
        +nom: str
    }
    class Filiere {
        +nom: str
    }
    class Formation {
        +intitule: str
        +grade: LICENCE|MASTER|DOCTORAT|PRO
    }
    class Semestre {
        +numero: int
    }
    class UniteEnseignement {
        +code: str
        +intitule: str
        +credits_ects: decimal
    }
    class ElementConstitutif {
        +code: str
        +intitule: str
        +credits_ects: decimal
        +volume_horaire: int
    }
    class GroupeApprenants {
        +nom: str
        +type: TD|TP|LIBRE
    }
    class Discipline {
        +code: str
        +nom: str
    }
    class Chapitre {
        +titre: str
        +rang: int
    }
    class Competence {
        +code: str
        +libelle: str
    }

    Pays "1" *-- "0..*" Region
    Region "1" -- "0..*" Etablissement
    TypeEtablissement "1" -- "0..*" Etablissement
    Etablissement "1" *-- "0..*" ParametreInstitutionnel
    Etablissement "1" *-- "0..*" AnneeAcademique
    ReferentielPedagogique "1" *-- "0..*" Discipline
    ReferentielPedagogique "0..1" -- "0..*" Etablissement : étend
    Etablissement "1" *-- "0..*" Cycle
    Cycle "1" *-- "1..*" Niveau
    Niveau "1" -- "0..*" Classe
    Serie "0..1" -- "0..*" Classe
    AnneeAcademique "1" -- "0..*" Classe
    Etablissement "1" *-- "0..*" Departement
    Departement "1" *-- "0..*" Filiere
    Filiere "1" *-- "0..*" Formation
    Formation "1" *-- "1..*" Semestre
    Semestre "1" *-- "0..*" UniteEnseignement
    UniteEnseignement "1" *-- "1..*" ElementConstitutif
    Discipline "0..1" -- "0..*" ElementConstitutif
    Discipline "1" *-- "0..*" Chapitre
    Niveau "0..*" -- "0..*" Chapitre
    Chapitre "0..*" -- "0..*" Competence
    ReferentielPedagogique "1" *-- "0..*" Competence
    Classe "0..1" -- "0..*" GroupeApprenants
    ElementConstitutif "0..1" -- "0..*" GroupeApprenants
```

## 3. Utilisateurs et habilitations

```mermaid
classDiagram
    direction LR
    class Utilisateur {
        +uuid: uuid
        +email: str
        +telephone: str
        +nom: str
        +prenoms: str
        +date_naissance: date
        +langue: str
        +mot_de_passe: hash_argon2
        +totp_actif: bool
        +actif: bool
        +est_mineur() bool
    }
    class AppartenanceEtablissement {
        +date_debut: date
        +date_fin: date
        +statut: ACTIVE|SUSPENDUE|CLOSE
    }
    class Role {
        +code: str
        +libelle: str
        +exige_2fa: bool
        +systeme: bool
    }
    class Permission {
        +code: str
        +description: str
    }
    class AffectationRole {
        +type_perimetre: ETAB|DEPT|FILIERE|CLASSE|DISCIPLINE|UE|EC
        +perimetre_id: bigint
        +date_debut: date
        +date_fin: date
    }
    class AffectationEnseignant {
        +annee: AnneeAcademique
        +cible_type: CLASSE|UE|EC|GROUPE
        +cible_id: bigint
        +discipline: Discipline
    }
    class RattachementApprenant {
        +annee: AnneeAcademique
        +cible_type: CLASSE|UE|EC|GROUPE
        +cible_id: bigint
        +source: SAISIE|IMPORT|SYNCHRO
    }
    class RattachementParent {
        +lien: PERE|MERE|TUTEUR|AUTRE
        +verifie: bool
    }
    class Consentement {
        +finalite: str
        +version_texte: str
        +accorde: bool
        +date: datetime
        +preuve: Fichier
    }
    Utilisateur "1" -- "0..*" AppartenanceEtablissement
    AppartenanceEtablissement "1" -- "0..*" AffectationRole
    Role "1" -- "0..*" AffectationRole
    Role "0..*" -- "0..*" Permission
    Utilisateur "1" -- "0..*" AffectationEnseignant
    Utilisateur "1" -- "0..*" RattachementApprenant
    Utilisateur "1" -- "0..*" RattachementParent : parent
    Utilisateur "1" -- "0..*" RattachementParent : apprenant
    Utilisateur "1" -- "0..*" Consentement : concerne
    Utilisateur "0..1" -- "0..*" Consentement : donné par
```

## 4. Gestion documentaire et workflow

```mermaid
classDiagram
    direction TB
    class TypeDocument {
        +code: str
        +libelle: str
        +ordre_enseignement: str
        +sensible: bool
    }
    class ModeleDocument {
        +nom: str
        +structure: json
        +entete: json
        +actif: bool
    }
    class Document {
        +uuid: uuid
        +titre: str
        +statut: StatutDocument
        +confidentialite: PUBLIC|INTERNE|CONFIDENTIEL
        +personnel: bool
        +langue: str
        +duree_minutes: int
        +prerequis: text
        +version_courante: VersionDocument
        +origine: Document
        +soumettre()
        +publier(cible)
        +archiver()
        +reconduire(annee) Document
    }
    class StatutDocument {
        <<enumeration>>
        BROUILLON
        SOUMIS
        A_REVISER
        VALIDE
        VERROUILLE
        PUBLIE
        ARCHIVE
    }
    class VersionDocument {
        +numero: str
        +contenu: json
        +empreinte_sha256: char64
        +figee: bool
        +commentaire: str
        +cree_le: datetime
    }
    class AuteurDocument {
        +role: AUTEUR|CO_AUTEUR
        +droit: LECTURE|MODIFICATION
    }
    class Licence {
        +code: str
        +libelle: str
        +url: str
    }
    class MotCle {
        +libelle: str
        +controle: bool
    }
    class Fichier {
        +cle_objet: str
        +nom_origine: str
        +type_mime: str
        +taille_octets: bigint
        +sha256: char64
        +chiffre: bool
        +statut_analyse: EN_ATTENTE|SAIN|INFECTE|REJETE
        +texte_extrait: longtext
    }
    class Workflow {
        +nom: str
        +actif: bool
    }
    class EtapeWorkflow {
        +rang: int
        +nom: str
        +delai_jours: int
        +regle_designation: ROLE|NOMINATIF
    }
    class TransitionWorkflow {
        +de: StatutDocument
        +vers: StatutDocument
        +action: str
        +garde: str
    }
    class Validation {
        +decision: EN_ATTENTE|VALIDE|A_REVISER|REJETE
        +echeance: datetime
        +decide_le: datetime
        +signature: char64
    }
    class CommentaireValidation {
        +texte: text
        +ancrage: json
    }
    class HistoriqueStatut {
        +de: StatutDocument
        +vers: StatutDocument
        +date: datetime
        +motif: str
    }
    class Partage {
        +droit: LECTURE|MODIFICATION
        +expire_le: datetime
    }
    class Publication {
        +cible_type: CLASSE|GROUPE|UE|EC|ETAB|OUVERTE
        +cible_id: bigint
        +obligatoire: bool
        +date_publication: datetime
        +statut: PROGRAMMEE|EFFECTIVE|RETIREE
    }
    class Favori
    class Consultation {
        +date: datetime
        +type: APERCU|TELECHARGEMENT
    }
    class Signalement {
        +motif: str
        +statut: OUVERT|TRAITE|REJETE
    }

    TypeDocument "1" -- "0..*" ModeleDocument
    TypeDocument "1" -- "0..*" Document
    ModeleDocument "0..1" -- "0..*" Document
    Document "1" *-- "1..*" VersionDocument
    Document "1" *-- "1..*" AuteurDocument
    Licence "1" -- "0..*" Document
    Document "0..*" -- "0..*" MotCle
    VersionDocument "0..*" -- "0..*" Fichier
    TypeDocument "1" -- "0..*" Workflow
    Workflow "1" *-- "1..*" EtapeWorkflow
    Workflow "1" *-- "1..*" TransitionWorkflow
    VersionDocument "1" -- "0..*" Validation
    EtapeWorkflow "1" -- "0..*" Validation
    Validation "1" *-- "0..*" CommentaireValidation
    Document "1" *-- "1..*" HistoriqueStatut
    Document "1" -- "0..*" Partage
    Document "1" -- "0..*" Publication
    Document "1" -- "0..*" Favori
    Document "1" -- "0..*" Consultation
    Document "1" -- "0..*" Signalement
    Document -- StatutDocument
```

## 5. Évaluations et correction

```mermaid
classDiagram
    direction TB
    class Evaluation {
        +type: DEVOIR|COMPOSITION|EXAMEN_S1|EXAMEN_S2|QCM|PROJET
        +date_epreuve: datetime
        +duree_minutes: int
        +mode_notation: POINTS|COMPETENCES
    }
    class BanqueQuestion {
        +nom: str
        +partagee: bool
    }
    class Question {
        +enonce: json
        +type: QCM|VRAI_FAUX|COURTE|PROBLEME
        +reponses: json
        +difficulte: int
        +points_defaut: decimal
    }
    class Bareme {
        +total: decimal
        +fige: bool
    }
    class CritereEvaluation {
        +code: str
        +libelle: str
        +points_max: decimal
        +rang: int
        +parent: CritereEvaluation
        +competence: Competence
    }
    class SessionCorrection {
        +statut: SessionStatut
        +date_limite_depot: datetime
        +anonyme: bool
        +double_correction: bool
        +seuil_arbitrage: decimal
        +date_restitution: datetime
        +delai_revision_jours: int
    }
    class Copie {
        +statut: CopieStatut
        +depose_le: datetime
        +recu_le: datetime
        +en_retard: bool
        +fichier_original: Fichier
        +fichier_annote: Fichier
    }
    class Anonymat {
        +numero: str
        +identite_chiffree: blob
        +leve_le: datetime
    }
    class AffectationCorrecteur {
        +rang_correction: 1|2
        +role: CORRECTEUR|ARBITRE
    }
    class Correction {
        +statut: EN_COURS|TERMINEE
        +total: decimal
    }
    class Annotation {
        +page: int
        +type: SURLIGNAGE|COMMENTAIRE|SYMBOLE|TRACE
        +geometrie: json
        +texte: text
    }
    class CommentaireType {
        +texte: str
    }
    class PointQuestion {
        +points: decimal
        +maitrise: ACQUIS|EN_COURS|NON_ACQUIS
        +origine: MANUELLE|AUTO_QCM|IA_VALIDEE
    }
    class Note {
        +valeur: decimal
        +verrouillee: bool
        +verrouillee_le: datetime
    }
    class Arbitrage {
        +ecart: decimal
        +decision: decimal
        +motif: text
    }
    class DemandeRevision {
        +motif: text
        +statut: OUVERTE|ACCEPTEE|REFUSEE
        +reponse: text
    }
    class AutorisationModificationNote {
        +motif: text
        +accorde_par: Utilisateur
    }
    class Restitution {
        +date: datetime
        +statut: PROGRAMMEE|EFFECTUEE
    }
    Evaluation "1" -- "1" Bareme
    Evaluation "0..1" -- "0..1" Document : sujet
    Bareme "1" *-- "1..*" CritereEvaluation
    BanqueQuestion "1" *-- "0..*" Question
    Evaluation "0..*" -- "0..*" Question
    Evaluation "1" -- "1..*" SessionCorrection
    SessionCorrection "1" *-- "0..*" Copie
    Copie "1" -- "0..1" Anonymat
    SessionCorrection "1" -- "0..*" AffectationCorrecteur
    Copie "1" -- "0..*" AffectationCorrecteur
    AffectationCorrecteur "1" -- "0..1" Correction
    Correction "1" *-- "0..*" Annotation
    Correction "1" *-- "0..*" PointQuestion
    CritereEvaluation "1" -- "0..*" PointQuestion
    Copie "1" -- "0..1" Note
    Copie "1" -- "0..1" Arbitrage
    Note "1" -- "0..*" DemandeRevision
    Note "1" -- "0..*" AutorisationModificationNote
    SessionCorrection "1" -- "0..1" Restitution
    SessionCorrection "1" -- "0..*" CommentaireType
```

## 6. Gestion financière

```mermaid
classDiagram
    direction TB
    class EntreeCatalogue {
        +visible: bool
        +pages_apercu: int
        +consentement_auteur_le: datetime
    }
    class Tarif {
        +mode: GRATUIT|UNITE|ABONNEMENT|PACK
        +montant: decimal_14_2
        +devise: char3
        +debut: datetime
        +fin: datetime
    }
    class Pack {
        +nom: str
        +montant: decimal_14_2
    }
    class Commande {
        +reference: str
        +statut: CommandeStatut
        +montant_total: decimal_14_2
        +cle_idempotence: str
    }
    class LigneCommande {
        +prix_unitaire: decimal_14_2
        +quantite: int
    }
    class MoyenPaiement {
        +code: WAVE|ORANGE_MONEY|FREE_MONEY|CARTE
        +actif: bool
    }
    class FournisseurPaiement {
        +code: PAYDUNYA|PAYTECH|CINETPAY|SANDBOX
        +environnement: SANDBOX|PRODUCTION
    }
    class Transaction {
        +reference_externe: str
        +montant: decimal_14_2
        +statut: TransactionStatut
        +initiee_le: datetime
        +confirmee_le: datetime
    }
    class ConfirmationPaiement {
        +charge_utile_empreinte: char64
        +signature_valide: bool
        +recue_le: datetime
        +verifiee_serveur: bool
    }
    class Recu {
        +numero: str
        +emis_le: datetime
    }
    class Remboursement {
        +motif: DEFECTUEUX|DOUBLE_DEBIT|AUTRE
        +montant: decimal_14_2
        +statut: DEMANDE|VALIDE|EXECUTE|REFUSE
    }
    class DroitTelechargement {
        +jeton_hash: char64
        +max_telechargements: int
        +nb_telechargements: int
        +expire_le: datetime
    }
    class HistoriqueTelechargement {
        +date: datetime
        +ip: str
    }
    class Abonnement {
        +formule: MENSUEL|ANNUEL
        +type: INDIVIDUEL|FAMILLE|ETABLISSEMENT
    }
    class CodePromotionnel {
        +code: str
        +remise: decimal
    }
    class RepartitionRevenu {
        +part_auteur: decimal
        +part_etablissement: decimal
        +part_plateforme: decimal
    }
    EntreeCatalogue "1" -- "1..*" Tarif
    Pack "0..*" -- "1..*" EntreeCatalogue
    Commande "1" *-- "1..*" LigneCommande
    LigneCommande "0..*" -- "1" EntreeCatalogue
    Commande "1" -- "0..*" Transaction
    FournisseurPaiement "1" -- "0..*" Transaction
    MoyenPaiement "1" -- "0..*" Transaction
    Transaction "1" -- "0..*" ConfirmationPaiement
    Commande "1" -- "0..1" Recu
    Transaction "1" -- "0..*" Remboursement
    LigneCommande "1" -- "0..1" DroitTelechargement
    DroitTelechargement "1" -- "0..*" HistoriqueTelechargement
    Abonnement "0..*" -- "0..*" EntreeCatalogue
    CodePromotionnel "0..1" -- "0..*" Commande
    EntreeCatalogue "1" -- "0..1" RepartitionRevenu
```

## 7. Intelligence artificielle

```mermaid
classDiagram
    direction LR
    class FournisseurIA {
        +nom: str
        +type: API|OPEN_SOURCE|LOCAL|OCR|HTR|SIMILITUDE
        +hebergement: NATIONAL|ETRANGER|LOCAL
        +autorise_donnees_apprenants: bool
        +sans_entrainement: bool
    }
    class ModeleIA {
        +nom: str
        +version: str
        +capacites: json
    }
    class PolitiqueIA {
        +ia_active: bool
        +transfert_externe_autorise: bool
    }
    class TraitementIA {
        +type: CREATION|CORRECTION|TRANSCRIPTION|SIMILITUDE|DETECTION_IA|RETOUR|SYNTHESE|RECOMMANDATION
        +statut: EN_FILE|EN_COURS|TERMINE|ECHEC|SERVICE_NON_CONFIGURE
        +entree_anonymisee: bool
        +demande_par: Utilisateur
        +cout: decimal
    }
    class PropositionIA {
        +contenu: json
        +limites: text
        +statut: PROPOSEE|ACCEPTEE|MODIFIEE|REJETEE
    }
    class ValidationHumaine {
        +decision: ACCEPTEE|MODIFIEE|REJETEE
        +valeur_finale: json
        +date: datetime
    }
    class RapportSimilitude {
        +taux: decimal
        +passages: json
        +sources: json
    }
    class RetourPedagogique {
        +texte: text
        +envoye: bool
    }
    class AnalyseCompetence {
        +niveau: ACQUIS|EN_COURS|NON_ACQUIS
        +indicateurs: json
    }
    class Recommandation {
        +score: decimal
        +motif: str
    }
    FournisseurIA "1" *-- "1..*" ModeleIA
    ModeleIA "1" -- "0..*" TraitementIA
    PolitiqueIA "1" -- "0..*" FournisseurIA : autorise
    TraitementIA "1" *-- "0..*" PropositionIA
    PropositionIA "1" -- "0..1" ValidationHumaine
    TraitementIA "1" -- "0..1" RapportSimilitude
    PropositionIA <|-- RetourPedagogique
    TraitementIA "1" -- "0..*" AnalyseCompetence
    TraitementIA "1" -- "0..*" Recommandation
```

## 8. Sécurité et traçabilité

```mermaid
classDiagram
    direction LR
    class JournalAudit {
        +date: datetime
        +acteur: Utilisateur
        +action: str
        +objet_type: str
        +objet_id: bigint
        +ip: str
        +details: json
        +empreinte_chainee: char64
    }
    class JournalConnexion {
        +date: datetime
        +succes: bool
        +methode: MDP|SSO|2FA
        +ip: str
        +agent: str
    }
    class EvenementSecurite {
        +gravite: INFO|ALERTE|CRITIQUE
        +type: ACCES_REFUSE|FORCE_BRUTE|WEBHOOK_INVALIDE|FICHIER_INFECTE
        +traite: bool
    }
    class HistoriqueModification {
        +table: str
        +ligne_id: bigint
        +avant: json
        +apres: json
        +date: datetime
    }
    class OutboxEvenement {
        +type: str
        +agregat_id: bigint
        +charge_utile: json
        +traite_le: datetime
        +tentatives: int
    }
    JournalAudit ..> EvenementSecurite : peut déclencher
```

Le journal d'audit est en **ajout seul** : le compte applicatif n'a pas le droit `UPDATE`/`DELETE` sur cette table (privilège MariaDB au niveau table), et chaque ligne contient l'empreinte de la précédente (chaînage) pour détecter une altération.
