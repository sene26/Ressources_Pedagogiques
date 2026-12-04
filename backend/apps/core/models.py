"""Modèles de base : identifiants, horodatage, isolation par établissement, outbox."""
from __future__ import annotations

import uuid

from django.db import models

from .tenant import (
    EtablissementIncoherent,
    acces_global_actif,
    etablissement_courant,
    exiger_etablissement,
)


class ModeleHorodate(models.Model):
    cree_le = models.DateTimeField(auto_now_add=True)
    modifie_le = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class ModeleUUID(models.Model):
    """Identifiant interne BIGINT + UUID exposé par l'API (pas d'identifiant devinable)."""

    uuid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    class Meta:
        abstract = True


class TenantScopedQuerySet(models.QuerySet):
    pass


class TenantScopedManager(models.Manager.from_queryset(TenantScopedQuerySet)):
    """Gestionnaire par défaut des modèles locaux.

    - Filtre automatiquement sur l'établissement actif.
    - Lève `ContexteEtablissementAbsent` si aucun établissement n'est actif,
      sauf à l'intérieur d'un bloc `acces_tous_etablissements(motif)`.
    """

    def get_queryset(self):
        qs = super().get_queryset()
        if acces_global_actif():
            return qs
        return qs.filter(etablissement_id=exiger_etablissement())


class TenantScopedModel(models.Model):
    """Base de toute table locale (architecture/05 §2 : classe « locale »)."""

    etablissement = models.ForeignKey(
        "institutions.Etablissement",
        on_delete=models.PROTECT,
        related_name="+",
        editable=False,
    )

    objects = TenantScopedManager()
    # Accès non filtré, explicite et repérable en revue de code et par l'analyse statique.
    all_tenants = models.Manager()

    class Meta:
        abstract = True
        default_manager_name = "objects"
        base_manager_name = "all_tenants"

    @classmethod
    def from_db(cls, db, field_names, values):
        instance = super().from_db(db, field_names, values)
        instance._etablissement_initial = instance.__dict__.get("etablissement_id")
        return instance

    def save(self, *args, **kwargs):
        actif = etablissement_courant()
        if self.etablissement_id is None:
            self.etablissement_id = exiger_etablissement()
        elif actif is not None and self.etablissement_id != actif:
            raise EtablissementIncoherent(
                "L'objet appartient à un autre établissement que l'établissement actif."
            )
        initial = getattr(self, "_etablissement_initial", None)
        if initial is not None and initial != self.etablissement_id:
            raise EtablissementIncoherent("L'établissement d'un objet ne peut pas changer.")
        super().save(*args, **kwargs)
        self._etablissement_initial = self.etablissement_id

    def delete(self, *args, **kwargs):
        actif = etablissement_courant()
        if actif is not None and self.etablissement_id != actif:
            raise EtablissementIncoherent("Suppression hors de l'établissement actif.")
        return super().delete(*args, **kwargs)


class OutboxEvenement(models.Model):
    """Outbox transactionnelle (architecture §6.2) : écrite dans la même transaction
    que la modification métier, puis consommée par un worker."""

    etablissement = models.ForeignKey(
        "institutions.Etablissement", null=True, blank=True, on_delete=models.PROTECT, related_name="+"
    )
    type_evenement = models.CharField(max_length=60)
    agregat_type = models.CharField(max_length=40)
    agregat_id = models.PositiveBigIntegerField()
    charge_utile = models.JSONField(default=dict)
    tentatives = models.PositiveSmallIntegerField(default=0)
    derniere_erreur = models.TextField(blank=True, default="")
    traite_le = models.DateTimeField(null=True, blank=True)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "outbox_evenement"
        indexes = [models.Index(fields=["traite_le", "id"], name="ix_outbox_a_traiter")]
