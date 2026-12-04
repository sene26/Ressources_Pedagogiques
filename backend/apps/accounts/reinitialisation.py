"""Mot de passe oublié et activation de compte par lien à usage unique (F-03)."""
from __future__ import annotations

import hashlib
import logging
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone

from apps.core import sms

from .jetons import revoquer_tout
from .models import JetonReinitialisation, Utilisateur, normaliser_identifiant

journal = logging.getLogger(__name__)

DUREES = {
    JetonReinitialisation.Motif.OUBLI: timedelta(minutes=30),
    JetonReinitialisation.Motif.ACTIVATION: timedelta(hours=72),
}


class LienInvalide(Exception):
    pass


def _empreinte(valeur: str) -> str:
    return hashlib.sha256(valeur.encode()).hexdigest()


def creer_lien(utilisateur: Utilisateur, motif: str) -> str:
    """Invalide les liens précédents du même motif et renvoie l'URL du nouveau lien."""
    JetonReinitialisation.objects.filter(utilisateur=utilisateur, motif=motif, utilise_le__isnull=True).update(
        utilise_le=timezone.now()
    )
    valeur = secrets.token_urlsafe(32)
    JetonReinitialisation.objects.create(
        utilisateur=utilisateur, empreinte=_empreinte(valeur), motif=motif, expire_le=timezone.now() + DUREES[motif]
    )
    return f"{settings.FRONTEND_URL.rstrip('/')}/reinitialiser?jeton={valeur}"


def envoyer_lien(utilisateur: Utilisateur, motif: str) -> str:
    """Envoie le lien par e-mail, sinon par SMS. Renvoie le canal utilisé ou « aucun »."""
    lien = creer_lien(utilisateur, motif)
    if motif == JetonReinitialisation.Motif.ACTIVATION:
        sujet = "Activation de votre compte"
        corps = (f"Bonjour {utilisateur.prenoms},\n\nUn compte a été créé pour vous sur la plateforme pédagogique.\n"
                 f"Choisissez votre mot de passe (lien valable 72 heures) :\n{lien}\n")
    else:
        sujet = "Réinitialisation de votre mot de passe"
        corps = (f"Bonjour {utilisateur.prenoms},\n\nPour choisir un nouveau mot de passe (lien valable 30 minutes) :\n"
                 f"{lien}\n\nSi vous n'êtes pas à l'origine de cette demande, ignorez ce message.\n")
    if utilisateur.email:
        send_mail(sujet, corps, settings.DEFAULT_FROM_EMAIL, [utilisateur.email])
        return "email"
    if utilisateur.telephone:
        try:
            sms.envoyer(utilisateur.telephone, f"{sujet} : {lien}")
            return "sms"
        except sms.SmsNonConfigure:
            journal.warning("Lien non envoyé à l'utilisateur %s : passerelle SMS non configurée.", utilisateur.pk)
    return "aucun"


def demander(identifiant: str) -> None:
    """Toujours silencieux vis-à-vis de l'appelant : ne révèle pas l'existence du compte."""
    utilisateur = Utilisateur.objects.filter(identifiant=normaliser_identifiant(identifiant), is_active=True).first()
    if utilisateur is not None:
        envoyer_lien(utilisateur, JetonReinitialisation.Motif.OUBLI)


@transaction.atomic
def appliquer(valeur: str, mot_de_passe: str) -> Utilisateur:
    jeton = (
        JetonReinitialisation.objects.select_for_update().select_related("utilisateur")
        .filter(empreinte=_empreinte(valeur or "")).first()
    )
    if jeton is None or jeton.utilise_le is not None or jeton.expire_le <= timezone.now():
        raise LienInvalide("Lien invalide ou expiré : faites une nouvelle demande.")
    utilisateur = jeton.utilisateur
    if not utilisateur.is_active:
        raise LienInvalide("Compte désactivé.")
    validate_password(mot_de_passe, utilisateur)  # lève ValidationError
    utilisateur.set_password(mot_de_passe)
    utilisateur.save(update_fields=["password"])
    jeton.utilise_le = timezone.now()
    jeton.save(update_fields=["utilise_le"])
    revoquer_tout(utilisateur)
    return utilisateur
