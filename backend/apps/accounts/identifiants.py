"""Normalisation et contrôle des identifiants de connexion (sans dépendance à Django)."""
import re

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def normaliser_identifiant(valeur: str) -> str:
    valeur = (valeur or "").strip()
    if "@" in valeur:
        return valeur.lower()
    return "".join(c for c in valeur if c.isdigit() or c == "+")


def est_email(valeur: str) -> bool:
    return bool(_EMAIL.match(valeur))


def est_telephone(valeur: str) -> bool:
    chiffres = valeur.lstrip("+")
    return chiffres.isdigit() and 8 <= len(chiffres) <= 15 and valeur.count("+") <= 1


def est_valide(identifiant_normalise: str) -> bool:
    return est_email(identifiant_normalise) or est_telephone(identifiant_normalise)
