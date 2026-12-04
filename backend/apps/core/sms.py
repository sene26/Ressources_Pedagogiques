"""Passerelle SMS (AMB-13) : interface et adaptateurs.

Aucun prestataire n'est contractualisé : tant que SMS_PASSERELLE n'est pas configurée,
`envoyer` lève SmsNonConfigure — le message n'est jamais présenté comme envoyé (PM §21).
"""
from __future__ import annotations

import logging

from django.conf import settings

journal = logging.getLogger(__name__)


class SmsNonConfigure(Exception):
    pass


def passerelle_configuree() -> bool:
    return bool(getattr(settings, "SMS_PASSERELLE", ""))


def envoyer(numero: str, texte: str) -> None:
    passerelle = getattr(settings, "SMS_PASSERELLE", "")
    if not passerelle:
        raise SmsNonConfigure("Aucune passerelle SMS n'est configurée.")
    # Les adaptateurs des prestataires (sprint 11) seront branchés ici selon SMS_PASSERELLE.
    raise SmsNonConfigure(f"Passerelle SMS « {passerelle} » inconnue.")
