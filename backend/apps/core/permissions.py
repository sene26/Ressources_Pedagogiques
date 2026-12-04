"""Adaptation du moteur d'autorisation à DRF et résolution de l'établissement actif."""
from __future__ import annotations

import uuid

from rest_framework import exceptions

from . import authz, tenant


ENTETE_ETABLISSEMENT = "HTTP_X_ETABLISSEMENT"


def journaliser_refus(request, motif: str, *, ressource=None, confidentiel: bool = False) -> None:
    """Trace un refus dans les événements de sécurité (RP-05). Import tardif : audit dépend de core."""
    from apps.audit.services import evenement_securite

    evenement_securite(
        type_evenement="ACCES_CONFIDENTIEL_REFUSE" if confidentiel else "ACCES_REFUSE",
        gravite="ALERTE" if confidentiel else "INFO",
        utilisateur=getattr(request, "user", None),
        details={
            "motif": motif,
            "chemin": request.path,
            "methode": request.method,
            "ressource": type(ressource).__name__ if ressource is not None else None,
            "ressource_id": getattr(ressource, "pk", None),
        },
    )


def exiger(request, action: str, ressource, *, type_ressource: str | None = None, contexte=None):
    """Lève 403 (ou 404 pour une ressource confidentielle, sans en confirmer l'existence)."""
    decision = authz.verifier(request.user, action, ressource, type_ressource=type_ressource, contexte=contexte)
    if not decision:
        journaliser_refus(request, decision.motif, ressource=ressource, confidentiel=decision.confidentiel)
        if decision.confidentiel:
            raise exceptions.NotFound()
        raise exceptions.PermissionDenied(detail="Action non autorisée.")
    return decision


def resoudre_etablissement(request):
    """Lit l'en-tête X-Etablissement et vérifie l'appartenance active (barrière ①)."""
    from apps.accounts.models import AppartenanceEtablissement
    from apps.institutions.models import Etablissement

    brut = request.META.get(ENTETE_ETABLISSEMENT)
    if not brut:
        raise exceptions.ValidationError({"X-Etablissement": "En-tête obligatoire pour cette ressource."})
    try:
        valeur = uuid.UUID(brut)
    except ValueError as exc:
        raise exceptions.ValidationError({"X-Etablissement": "UUID invalide."}) from exc

    etab = Etablissement.objects.filter(uuid=valeur, actif=True).first()
    autorise = etab is not None and AppartenanceEtablissement.objects.filter(
        utilisateur=request.user, etablissement=etab, statut="ACTIVE"
    ).exists()
    if not autorise:
        from apps.audit.services import evenement_securite

        evenement_securite(
            type_evenement="TENANT_INCOHERENT",
            gravite="ALERTE",
            utilisateur=request.user,
            details={"etablissement_demande": brut, "chemin": request.path},
        )
        # 403 identique que l'établissement existe ou non : pas d'énumération.
        raise exceptions.PermissionDenied(detail="Établissement non autorisé.")
    return etab


class VueEtablissementMixin:
    """À placer en premier dans les vues DRF portant sur des données locales.

    Après authentification, résout l'établissement actif et l'installe dans le
    contexte pour toute la durée de la requête (le middleware le réinitialise).
    """

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        etab = resoudre_etablissement(request)
        request.etablissement = etab
        tenant.definir_pour_requete(etab.id)
