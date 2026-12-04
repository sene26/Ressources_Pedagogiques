"""Émission et vérification des jetons (architecture §3).

- Jeton d'accès : JWT signé, 10 minutes, transmis dans l'en-tête Authorization.
- Jeton de rafraîchissement : valeur aléatoire opaque (pas un JWT), cookie HttpOnly,
  stockée hachée, rotative, révocable.
"""
from __future__ import annotations

import hashlib
import secrets
import uuid
from datetime import UTC, datetime, timedelta

import jwt
from django.conf import settings
from django.db import transaction
from django.utils import timezone

from .models import JetonRafraichissement, Utilisateur


class JetonInvalide(Exception):
    pass


def _conf():
    return settings.JWT


def emettre_acces(utilisateur: Utilisateur) -> str:
    maintenant = datetime.now(tz=UTC)
    charge = {
        "sub": str(utilisateur.uuid),
        "type": "acces",
        "iat": maintenant,
        "exp": maintenant + _conf()["DUREE_ACCES"],
        "jti": uuid.uuid4().hex,
    }
    return jwt.encode(charge, _conf()["CLE_SIGNATURE"], algorithm=_conf()["ALGORITHME"])


def lire_acces(jeton: str) -> Utilisateur:
    try:
        charge = jwt.decode(
            jeton, _conf()["CLE_SIGNATURE"], algorithms=[_conf()["ALGORITHME"]],
            options={"require": ["exp", "iat", "sub", "type"]},
        )
    except jwt.PyJWTError as exc:
        raise JetonInvalide("Jeton d'accès invalide ou expiré.") from exc
    if charge.get("type") != "acces":
        raise JetonInvalide("Type de jeton inattendu.")
    utilisateur = Utilisateur.objects.filter(uuid=charge["sub"], is_active=True).first()
    if utilisateur is None:
        raise JetonInvalide("Compte inexistant ou désactivé.")
    return utilisateur


DUREE_INTERMEDIAIRE_SECONDES = 300


def emettre_intermediaire(utilisateur: Utilisateur) -> str:
    """Jeton prouvant que le mot de passe est correct, en attente du second facteur (5 min).
    Il ne donne accès à aucune ressource (type distinct du jeton d'accès)."""
    maintenant = datetime.now(tz=UTC)
    charge = {
        "sub": str(utilisateur.uuid),
        "type": "second_facteur",
        "iat": maintenant,
        "exp": maintenant + timedelta(seconds=DUREE_INTERMEDIAIRE_SECONDES),
    }
    return jwt.encode(charge, _conf()["CLE_SIGNATURE"], algorithm=_conf()["ALGORITHME"])


def lire_intermediaire(jeton: str) -> Utilisateur:
    try:
        charge = jwt.decode(
            jeton, _conf()["CLE_SIGNATURE"], algorithms=[_conf()["ALGORITHME"]],
            options={"require": ["exp", "iat", "sub", "type"]},
        )
    except jwt.PyJWTError as exc:
        raise JetonInvalide("Étape de connexion expirée : recommencez.") from exc
    if charge.get("type") != "second_facteur":
        raise JetonInvalide("Type de jeton inattendu.")
    utilisateur = Utilisateur.objects.filter(uuid=charge["sub"], is_active=True).first()
    if utilisateur is None:
        raise JetonInvalide("Compte inexistant ou désactivé.")
    return utilisateur


def revoquer_tout(utilisateur: Utilisateur) -> None:
    """Ferme toutes les sessions (après changement de mot de passe ou de second facteur)."""
    JetonRafraichissement.objects.filter(utilisateur=utilisateur, revoque_le__isnull=True).update(
        revoque_le=timezone.now()
    )


def _empreinte(valeur: str) -> str:
    return hashlib.sha256(valeur.encode()).hexdigest()


def emettre_rafraichissement(utilisateur: Utilisateur, *, famille: uuid.UUID | None = None, ip: str = "") -> str:
    valeur = secrets.token_urlsafe(48)
    JetonRafraichissement.objects.create(
        utilisateur=utilisateur,
        empreinte=_empreinte(valeur),
        famille=famille or uuid.uuid4(),
        expire_le=timezone.now() + _conf()["DUREE_RAFRAICHISSEMENT"],
        ip=ip[:45],
    )
    return valeur


def faire_tourner(valeur: str, *, ip: str = "") -> tuple[Utilisateur, str]:
    """Échange un jeton de rafraîchissement contre un nouveau. Détecte la réutilisation.

    La révocation d'une famille est faite hors de la transaction de lecture, pour qu'elle
    soit conservée même si une exception est ensuite levée.
    """
    with transaction.atomic():
        jeton = (
            JetonRafraichissement.objects.select_for_update()
            .select_related("utilisateur")
            .filter(empreinte=_empreinte(valeur))
            .first()
        )
        if jeton is None:
            raise JetonInvalide("Jeton de rafraîchissement inconnu.")
        reutilise = jeton.remplace or jeton.revoque_le is not None
        if not reutilise:
            if jeton.expire_le <= timezone.now() or not jeton.utilisateur.is_active:
                raise JetonInvalide("Session expirée.")
            jeton.remplace = True
            jeton.save(update_fields=["remplace"])
            nouveau = emettre_rafraichissement(jeton.utilisateur, famille=jeton.famille, ip=ip)
            return jeton.utilisateur, nouveau

    # Réutilisation d'un jeton déjà consommé : vol présumé, toute la famille est révoquée.
    JetonRafraichissement.objects.filter(famille=jeton.famille, revoque_le__isnull=True).update(
        revoque_le=timezone.now()
    )
    from apps.audit.services import evenement_securite

    evenement_securite("JETON_REUTILISE", "CRITIQUE", utilisateur=jeton.utilisateur, details={"ip": ip})
    raise JetonInvalide("Jeton de rafraîchissement déjà utilisé.")


def revoquer(valeur: str) -> None:
    JetonRafraichissement.objects.filter(empreinte=_empreinte(valeur), revoque_le__isnull=True).update(
        revoque_le=timezone.now()
    )
