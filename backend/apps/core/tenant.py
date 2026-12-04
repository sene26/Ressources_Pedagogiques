"""Contexte d'établissement (tenant) de l'exécution courante.

Module volontairement sans dépendance à Django : il est partagé par les requêtes HTTP,
les tâches Celery et les commandes de gestion, et testable isolément.
Voir documentation/architecture/05-multi-etablissements.md §3 ①.
"""
from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar

_etablissement_courant: ContextVar[int | None] = ContextVar("etablissement_courant", default=None)
_acces_global: ContextVar[bool] = ContextVar("acces_global", default=False)


class ContexteEtablissementAbsent(RuntimeError):
    """Levée lorsqu'une donnée locale est lue ou écrite sans établissement actif."""


class EtablissementIncoherent(RuntimeError):
    """Levée lorsqu'un objet n'appartient pas à l'établissement actif."""


def etablissement_courant() -> int | None:
    return _etablissement_courant.get()


def exiger_etablissement() -> int:
    valeur = _etablissement_courant.get()
    if valeur is None:
        raise ContexteEtablissementAbsent(
            "Aucun établissement actif : la donnée demandée est locale à un établissement."
        )
    return valeur


def acces_global_actif() -> bool:
    return _acces_global.get()


@contextmanager
def contexte_etablissement(etablissement_id: int) -> Iterator[int]:
    """Active un établissement pour la durée du bloc (requête, tâche, test)."""
    if not isinstance(etablissement_id, int) or etablissement_id <= 0:
        raise ValueError("Identifiant d'établissement invalide.")
    jeton = _etablissement_courant.set(etablissement_id)
    try:
        yield etablissement_id
    finally:
        _etablissement_courant.reset(jeton)


@contextmanager
def acces_tous_etablissements(motif: str) -> Iterator[None]:
    """Lecture inter-établissements explicite, réservée aux traitements de plateforme.

    Le motif est obligatoire pour que chaque usage soit lisible en revue de code.
    """
    if not motif or not motif.strip():
        raise ValueError("Un motif est obligatoire pour un accès inter-établissements.")
    jeton = _acces_global.set(True)
    try:
        yield
    finally:
        _acces_global.reset(jeton)


def definir_pour_requete(etablissement_id: int | None):
    """Utilisé par la couche API : renvoie le jeton à passer à `reinitialiser`."""
    return _etablissement_courant.set(etablissement_id)


def reinitialiser(jeton) -> None:
    _etablissement_courant.reset(jeton)
