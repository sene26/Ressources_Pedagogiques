"""Écriture des journaux. À appeler depuis les services métier, dans leur transaction."""
from __future__ import annotations

import hashlib

from django.db import transaction
from django.utils import timezone

from apps.core.reseau import adresse_ip
from apps.core.tenant import etablissement_courant

from .chaine import GENESE, calculer_empreinte
from .models import EvenementSecurite, JournalAudit, JournalConnexion, TeteChaineAudit


def _requete(request) -> tuple[int | None, str, str]:
    if request is None:
        return None, "", ""
    user = getattr(request, "user", None)
    acteur = user.pk if user is not None and getattr(user, "is_authenticated", False) else None
    return acteur, adresse_ip(request), request.META.get("HTTP_USER_AGENT", "")[:255]


def journaliser(request, action: str, objet=None, *, resultat: str = "SUCCES", details: dict | None = None,
                etablissement_id: int | None = None, acteur_id: int | None = None) -> JournalAudit:
    """Ajoute une entrée chaînée au journal d'audit."""
    acteur_req, ip, agent = _requete(request)
    with transaction.atomic():
        tete, _ = TeteChaineAudit.objects.select_for_update().get_or_create(id=1, defaults={"empreinte": GENESE})
        entree = JournalAudit(
            etablissement_id=etablissement_id if etablissement_id is not None
            else getattr(objet, "etablissement_id", None) or etablissement_courant(),
            acteur_id=acteur_id if acteur_id is not None else acteur_req,
            action=action,
            objet_type=type(objet).__name__ if objet is not None else "",
            objet_id=getattr(objet, "pk", None),
            resultat=resultat,
            ip=ip,
            agent=agent,
            details=details,
            cree_le=timezone.now(),
            empreinte_precedente=tete.empreinte,
        )
        entree.empreinte = calculer_empreinte(tete.empreinte, entree.champs_chaines())
        entree.save()
        tete.empreinte = entree.empreinte
        tete.save(update_fields=["empreinte"])
    return entree


def evenement_securite(type_evenement: str, gravite: str, *, utilisateur=None, details: dict | None = None,
                       etablissement_id: int | None = None) -> EvenementSecurite:
    return EvenementSecurite.objects.create(
        etablissement_id=etablissement_id if etablissement_id is not None else etablissement_courant(),
        utilisateur_id=utilisateur.pk if utilisateur is not None and getattr(utilisateur, "is_authenticated", False) else None,
        type_evenement=type_evenement,
        gravite=gravite,
        details=details,
    )


def journal_connexion(utilisateur, *, succes: bool, request, identifiant_saisi: str = "", methode: str = "MDP"):
    _, ip, agent = _requete(request)
    return JournalConnexion.objects.create(
        utilisateur_id=utilisateur.pk if utilisateur is not None else None,
        identifiant_saisi_hash=hashlib.sha256(identifiant_saisi.encode()).hexdigest() if identifiant_saisi else "",
        methode=methode,
        succes=succes,
        ip=ip,
        agent=agent,
    )
