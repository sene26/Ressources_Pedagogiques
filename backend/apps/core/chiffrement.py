"""Chiffrement symétrique des petits secrets stockés en base (secrets TOTP).

Clé dérivée de CLE_CHIFFREMENT_SECRETS (environnement), distincte de la clé maîtresse
des fichiers confidentiels. Fernet = AES-128-CBC + HMAC-SHA256 (authentifié).
"""
import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


class SecretIllisible(Exception):
    pass


def _fernet() -> Fernet:
    cle = getattr(settings, "CLE_CHIFFREMENT_SECRETS", "")
    if not cle:
        raise ImproperlyConfigured("CLE_CHIFFREMENT_SECRETS n'est pas définie.")
    return Fernet(base64.urlsafe_b64encode(hashlib.sha256(cle.encode()).digest()))


def chiffrer(texte: str) -> str:
    return _fernet().encrypt(texte.encode()).decode()


def dechiffrer(jeton: str) -> str:
    try:
        return _fernet().decrypt(jeton.encode()).decode()
    except InvalidToken as exc:
        raise SecretIllisible("Secret illisible (clé modifiée ou donnée altérée).") from exc
