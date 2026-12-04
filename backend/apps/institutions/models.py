"""Structures institutionnelles globales (architecture/05 §2 : données « globales »)."""
from django.conf import settings
from django.db import models

from apps.core.models import ModeleHorodate, ModeleUUID, TenantScopedModel


class Pays(models.Model):
    code_iso = models.CharField(max_length=2, unique=True)
    nom = models.CharField(max_length=100)
    devise = models.CharField(max_length=3, default="XOF")
    langue_defaut = models.CharField(max_length=10, default="fr")

    class Meta:
        db_table = "pays"
        verbose_name_plural = "pays"
        ordering = ["nom"]

    def __str__(self):
        return self.nom


class Region(models.Model):
    pays = models.ForeignKey(Pays, on_delete=models.PROTECT, related_name="regions")
    code = models.CharField(max_length=20)
    nom = models.CharField(max_length=100)

    class Meta:
        db_table = "region"
        ordering = ["nom"]
        constraints = [models.UniqueConstraint(fields=["pays", "code"], name="uq_region")]

    def __str__(self):
        return self.nom


class OrdreEnseignement(models.TextChoices):
    PRIMAIRE = "PRIMAIRE", "Primaire"
    MOYEN = "MOYEN", "Moyen"
    SECONDAIRE = "SECONDAIRE", "Secondaire"
    SUPERIEUR = "SUPERIEUR", "Supérieur"
    PRO = "PRO", "Formation professionnelle"
    MIXTE = "MIXTE", "Mixte"


class TypeEtablissement(models.Model):
    Ordre = OrdreEnseignement

    code = models.CharField(max_length=30, unique=True)
    libelle = models.CharField(max_length=100)
    ordre_enseignement = models.CharField(max_length=20, choices=OrdreEnseignement.choices)

    class Meta:
        db_table = "type_etablissement"
        ordering = ["libelle"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(ordre_enseignement__in=OrdreEnseignement.values),
                name="ck_type_etab_ordre",
            )
        ]

    def __str__(self):
        return self.libelle


class Etablissement(ModeleUUID, ModeleHorodate):
    """Tenant. Table globale : elle n'hérite pas de TenantScopedModel."""

    TYPE_RESSOURCE = "Etablissement"

    type_etablissement = models.ForeignKey(TypeEtablissement, on_delete=models.PROTECT)
    region = models.ForeignKey(Region, on_delete=models.PROTECT)
    nom = models.CharField(max_length=255)
    sigle = models.CharField(max_length=30, blank=True, default="")
    code_officiel = models.CharField(max_length=50, unique=True, null=True, blank=True)
    logo_objet = models.CharField(max_length=255, blank=True, default="")
    langue_defaut = models.CharField(max_length=10, default="fr")
    fuseau_horaire = models.CharField(max_length=50, default="Africa/Dakar")
    devise = models.CharField(max_length=3, default="XOF")
    theme = models.JSONField(null=True, blank=True)
    actif = models.BooleanField(default=True)

    class Meta:
        db_table = "etablissement"
        ordering = ["nom"]

    def __str__(self):
        return self.sigle or self.nom


class ParametreInstitutionnel(TenantScopedModel):
    """Valeur d'un paramètre connu (voir `parametres.CATALOGUE`) pour un établissement."""

    TYPE_RESSOURCE = "ParametreInstitutionnel"

    cle = models.CharField(max_length=100)
    valeur = models.JSONField()
    modifie_par = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+"
    )
    modifie_le = models.DateTimeField(auto_now=True)

    class Meta(TenantScopedModel.Meta):
        db_table = "parametre_institutionnel"
        constraints = [models.UniqueConstraint(fields=["etablissement", "cle"], name="uq_parametre")]
