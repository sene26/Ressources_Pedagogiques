"""Double authentification (RG-40) : activation, vérification, codes de secours, réinitialisation."""
from __future__ import annotations

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.core.chiffrement import chiffrer, dechiffrer

from . import totp
from .models import CodeSecours, Utilisateur


class DeuxFacteursErreur(Exception):
    pass


def demarrer_activation(utilisateur: Utilisateur) -> dict:
    """Génère un nouveau secret (non actif tant qu'un premier code n'a pas été confirmé)."""
    if utilisateur.totp_actif:
        raise DeuxFacteursErreur("La double authentification est déjà active.")
    secret = totp.generer_secret()
    utilisateur.totp_secret = chiffrer(secret)
    utilisateur.totp_dernier_pas = None
    utilisateur.save(update_fields=["totp_secret", "totp_dernier_pas"])
    emetteur = getattr(settings, "NOM_PLATEFORME", "Plateforme pedagogique")
    return {"secret": secret, "uri": totp.uri_provisionnement(secret, utilisateur.identifiant, emetteur)}


@transaction.atomic
def confirmer_activation(utilisateur: Utilisateur, code: str) -> list[str]:
    utilisateur = Utilisateur.objects.select_for_update().get(pk=utilisateur.pk)
    if utilisateur.totp_actif or not utilisateur.totp_secret:
        raise DeuxFacteursErreur("Aucune activation en cours.")
    pas = totp.verifier(dechiffrer(utilisateur.totp_secret), code)
    if pas is None:
        raise DeuxFacteursErreur("Code incorrect.")
    utilisateur.totp_actif = True
    utilisateur.totp_dernier_pas = pas
    utilisateur.save(update_fields=["totp_actif", "totp_dernier_pas"])
    codes = totp.generer_codes_secours()
    CodeSecours.objects.filter(utilisateur=utilisateur).delete()
    CodeSecours.objects.bulk_create(
        [CodeSecours(utilisateur=utilisateur, empreinte=totp.empreinte_code_secours(c)) for c in codes]
    )
    return codes


@transaction.atomic
def verifier(utilisateur: Utilisateur, code: str) -> str | None:
    """Renvoie la méthode utilisée (« totp » ou « secours ») si le code est valide, sinon None.
    Le verrou sur la ligne utilisateur empêche d'utiliser deux fois le même code en parallèle."""
    utilisateur = Utilisateur.objects.select_for_update().get(pk=utilisateur.pk)
    if not utilisateur.totp_actif or not utilisateur.totp_secret:
        return None
    pas = totp.verifier(dechiffrer(utilisateur.totp_secret), code, dernier_pas=utilisateur.totp_dernier_pas)
    if pas is not None:
        utilisateur.totp_dernier_pas = pas
        utilisateur.save(update_fields=["totp_dernier_pas"])
        return "totp"
    if code and "-" in code:
        secours = CodeSecours.objects.filter(
            utilisateur=utilisateur, empreinte=totp.empreinte_code_secours(code), utilise_le__isnull=True
        ).first()
        if secours is not None:
            secours.utilise_le = timezone.now()
            secours.save(update_fields=["utilise_le"])
            return "secours"
    return None


@transaction.atomic
def reinitialiser(utilisateur: Utilisateur) -> None:
    """Téléphone perdu : l'utilisateur devra réactiver la double authentification à sa prochaine connexion."""
    Utilisateur.objects.filter(pk=utilisateur.pk).update(totp_actif=False, totp_secret="", totp_dernier_pas=None)
    CodeSecours.objects.filter(utilisateur=utilisateur).delete()
    from .jetons import revoquer_tout

    revoquer_tout(utilisateur)
