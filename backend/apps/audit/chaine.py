"""Chaînage cryptographique du journal d'audit (sans dépendance à Django).

Chaque entrée contient l'empreinte SHA-256 de son contenu canonique et de l'empreinte
précédente : toute modification ou suppression d'une entrée casse la chaîne.
"""
from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable
from typing import Any

GENESE = "0" * 64


def canonique(champs: dict[str, Any]) -> str:
    return json.dumps(champs, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str)


def calculer_empreinte(precedente: str, champs: dict[str, Any]) -> str:
    if len(precedente) != 64:
        raise ValueError("Empreinte précédente invalide.")
    return hashlib.sha256((precedente + "|" + canonique(champs)).encode("utf-8")).hexdigest()


def verifier_chaine(entrees: Iterable[tuple[str, str, dict[str, Any]]]) -> int | None:
    """Parcourt des triplets (empreinte_precedente, empreinte, champs) dans l'ordre.

    Renvoie l'index de la première entrée altérée, ou None si la chaîne est intègre.
    """
    attendue = GENESE
    for index, (precedente, empreinte, champs) in enumerate(entrees):
        if precedente != attendue or calculer_empreinte(precedente, champs) != empreinte:
            return index
        attendue = empreinte
    return None
