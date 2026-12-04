"""Journaux d'audit et de sécurité (CDC §6, RG-18, RP-05).

Pas de clés étrangères : l'écriture d'un journal ne doit jamais être bloquée par
une contrainte, et un journal survit à la suppression des objets qu'il décrit.
"""
from django.db import models


class JournalAudit(models.Model):
    class Resultat(models.TextChoices):
        SUCCES = "SUCCES"
        REFUS = "REFUS"
        ECHEC = "ECHEC"

    etablissement_id = models.PositiveBigIntegerField(null=True, blank=True)
    acteur_id = models.PositiveBigIntegerField(null=True, blank=True)
    action = models.CharField(max_length=60)
    objet_type = models.CharField(max_length=40)
    objet_id = models.PositiveBigIntegerField(null=True, blank=True)
    resultat = models.CharField(max_length=8, choices=Resultat.choices, default=Resultat.SUCCES)
    ip = models.CharField(max_length=45, blank=True, default="")
    agent = models.CharField(max_length=255, blank=True, default="")
    details = models.JSONField(null=True, blank=True)
    empreinte_precedente = models.CharField(max_length=64)
    empreinte = models.CharField(max_length=64)
    cree_le = models.DateTimeField()

    class Meta:
        db_table = "journal_audit"
        indexes = [
            models.Index(fields=["etablissement_id", "objet_type", "objet_id", "cree_le"], name="ix_audit_objet"),
            models.Index(fields=["acteur_id", "cree_le"], name="ix_audit_acteur"),
        ]

    def champs_chaines(self) -> dict:
        """Contenu couvert par l'empreinte (doit rester stable dans le temps)."""
        return {
            "etablissement_id": self.etablissement_id, "acteur_id": self.acteur_id, "action": self.action,
            "objet_type": self.objet_type, "objet_id": self.objet_id, "resultat": self.resultat,
            "ip": self.ip, "details": self.details, "cree_le": self.cree_le.isoformat(),
        }


class TeteChaineAudit(models.Model):
    """Ligne unique verrouillée (SELECT … FOR UPDATE) pour sérialiser l'ajout au journal :
    deux transactions concurrentes ne peuvent pas créer deux branches de chaîne."""

    id = models.PositiveSmallIntegerField(primary_key=True, default=1)
    empreinte = models.CharField(max_length=64)

    class Meta:
        db_table = "journal_audit_tete"
        constraints = [models.CheckConstraint(condition=models.Q(id=1), name="ck_tete_unique")]


class JournalConnexion(models.Model):
    utilisateur_id = models.PositiveBigIntegerField(null=True, blank=True)
    identifiant_saisi_hash = models.CharField(max_length=64, blank=True, default="")
    methode = models.CharField(max_length=5, default="MDP")
    succes = models.BooleanField()
    ip = models.CharField(max_length=45, blank=True, default="")
    agent = models.CharField(max_length=255, blank=True, default="")
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "journal_connexion"
        indexes = [
            models.Index(fields=["utilisateur_id", "cree_le"], name="ix_jc_user"),
            models.Index(fields=["ip", "cree_le"], name="ix_jc_ip"),
        ]


class EvenementSecurite(models.Model):
    class Type(models.TextChoices):
        ACCES_REFUSE = "ACCES_REFUSE"
        ACCES_CONFIDENTIEL_REFUSE = "ACCES_CONFIDENTIEL_REFUSE"
        FORCE_BRUTE = "FORCE_BRUTE"
        WEBHOOK_INVALIDE = "WEBHOOK_INVALIDE"
        FICHIER_INFECTE = "FICHIER_INFECTE"
        TENANT_INCOHERENT = "TENANT_INCOHERENT"
        JETON_REUTILISE = "JETON_REUTILISE"
        AUTRE = "AUTRE"

    class Gravite(models.TextChoices):
        INFO = "INFO"
        ALERTE = "ALERTE"
        CRITIQUE = "CRITIQUE"

    etablissement_id = models.PositiveBigIntegerField(null=True, blank=True)
    utilisateur_id = models.PositiveBigIntegerField(null=True, blank=True)
    type_evenement = models.CharField(max_length=30, choices=Type.choices)
    gravite = models.CharField(max_length=8, choices=Gravite.choices)
    details = models.JSONField(null=True, blank=True)
    traite = models.BooleanField(default=False)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "evenement_securite"
        indexes = [models.Index(fields=["etablissement_id", "traite", "gravite", "cree_le"], name="ix_es")]


class HistoriqueModification(models.Model):
    etablissement_id = models.PositiveBigIntegerField(null=True, blank=True)
    table_nom = models.CharField(max_length=64)
    ligne_id = models.PositiveBigIntegerField()
    acteur_id = models.PositiveBigIntegerField(null=True, blank=True)
    avant = models.JSONField(null=True, blank=True)
    apres = models.JSONField(null=True, blank=True)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "historique_modification"
        indexes = [models.Index(fields=["table_nom", "ligne_id", "cree_le"], name="ix_hm")]
