"""Mots de passe à usage unique basés sur le temps (TOTP, RFC 6238) et codes de secours.

Implémentation autonome (bibliothèque standard uniquement), compatible avec les
applications d'authentification usuelles (SHA-1, 6 chiffres, pas de 30 s).
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
import struct
import time
from urllib.parse import quote

PAS_SECONDES = 30
CHIFFRES = 6
FENETRE = 1  # tolérance d'un pas avant/après (décalage d'horloge du téléphone)


def generer_secret() -> str:
    return base64.b32encode(secrets.token_bytes(20)).decode().rstrip("=")


def _cle(secret: str) -> bytes:
    return base64.b32decode(secret.upper() + "=" * (-len(secret) % 8))


def code_pour_pas(secret: str, pas: int, chiffres: int = CHIFFRES) -> str:
    empreinte = hmac.new(_cle(secret), struct.pack(">Q", pas), hashlib.sha1).digest()
    decalage = empreinte[-1] & 0x0F
    nombre = (struct.unpack(">I", empreinte[decalage:decalage + 4])[0] & 0x7FFFFFFF) % 10**chiffres
    return f"{nombre:0{chiffres}d}"


def pas_courant(instant: float | None = None) -> int:
    return int((time.time() if instant is None else instant) // PAS_SECONDES)


def verifier(secret: str, code: str, *, dernier_pas: int | None = None, instant: float | None = None) -> int | None:
    """Renvoie le pas validé, ou None. Un pas déjà utilisé est refusé (anti-rejeu)."""
    code = "".join(c for c in (code or "") if c.isdigit())
    if len(code) != CHIFFRES:
        return None
    courant = pas_courant(instant)
    for pas in range(courant - FENETRE, courant + FENETRE + 1):
        if dernier_pas is not None and pas <= dernier_pas:
            continue
        if hmac.compare_digest(code_pour_pas(secret, pas), code):
            return pas
    return None


def uri_provisionnement(secret: str, compte: str, emetteur: str) -> str:
    libelle = quote(f"{emetteur}:{compte}")
    return (f"otpauth://totp/{libelle}?secret={secret}&issuer={quote(emetteur)}"
            f"&algorithm=SHA1&digits={CHIFFRES}&period={PAS_SECONDES}")


def generer_codes_secours(nombre: int = 10) -> list[str]:
    alphabet = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # sans caractères ambigus

    def bloc() -> str:
        return "".join(secrets.choice(alphabet) for _ in range(4))

    return [f"{bloc()}-{bloc()}" for _ in range(nombre)]


def empreinte_code_secours(code: str) -> str:
    return hashlib.sha256(code.strip().upper().replace(" ", "").encode()).hexdigest()
