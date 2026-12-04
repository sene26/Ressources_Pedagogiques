"""Moteur d'autorisation unique (architecture §5).

Point de décision : `verifier(sujet, action, ressource)` → `Decision`.
Le noyau n'importe pas Django : il est testable isolément. L'adaptation à DRF
(exception 403/404, journalisation) est dans `apps.core.permissions`.

Ordre d'évaluation :
  1. établissement de la ressource = établissement actif (sauf ressource globale) ;
  2. ressource confidentielle → seules les règles « nominatives » comptent,
     aucun rôle d'administration ne s'y substitue (RP-02) ;
  3. règles enregistrées pour (type de ressource, action) : la première qui
     autorise l'emporte ; à défaut, refus (tout est refusé par défaut).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from collections.abc import Callable
from typing import Any, Protocol

from .tenant import etablissement_courant


@dataclass(frozen=True)
class Decision:
    autorise: bool
    motif: str
    confidentiel: bool = False

    def __bool__(self) -> bool:  # permet `if verifier(...)`
        return self.autorise


AUTORISE = Decision(True, "autorisé")


class Sujet(Protocol):
    """Ce que le moteur attend d'un utilisateur."""

    id: int
    is_authenticated: bool

    def a_role(self, code_role: str, etablissement_id: int | None = None) -> bool: ...

    @property
    def est_admin_plateforme(self) -> bool: ...


Regle = Callable[[Any, Any, dict], bool]


@dataclass
class _RegleEnregistree:
    fonction: Regle
    nominative: bool
    nom: str


@dataclass
class Registre:
    regles: dict[tuple[str, str], list[_RegleEnregistree]] = field(default_factory=dict)

    def regle(self, type_ressource: str, action: str, *, nominative: bool = False):
        """Décorateur : enregistre une règle d'autorisation.

        `nominative=True` signale une règle fondée sur un droit nominatif (auteur,
        valideur désigné, correcteur désigné) : seules ces règles s'appliquent aux
        ressources confidentielles.
        """

        def decorer(fonction: Regle) -> Regle:
            self.regles.setdefault((type_ressource, action), []).append(
                _RegleEnregistree(fonction, nominative, fonction.__name__)
            )
            return fonction

        return decorer

    def verifier(self, sujet: Any, action: str, ressource: Any, *, type_ressource: str | None = None,
                 contexte: dict | None = None) -> Decision:
        contexte = dict(contexte or {})
        if sujet is None or not getattr(sujet, "is_authenticated", False):
            return Decision(False, "non authentifié")

        type_res = type_ressource or getattr(ressource, "TYPE_RESSOURCE", None) or type(ressource).__name__
        confidentiel = bool(getattr(ressource, "est_confidentiel", False))

        # 1. Établissement
        etab_ressource = getattr(ressource, "etablissement_id", None)
        etab_actif = etablissement_courant()
        contexte.setdefault("etablissement_id", etab_actif)
        if etab_ressource is not None and etab_actif is not None and etab_ressource != etab_actif:
            return Decision(False, "ressource d'un autre établissement", confidentiel)

        regles = self.regles.get((type_res, action), [])
        if not regles:
            return Decision(False, f"aucune règle pour {type_res}.{action}", confidentiel)

        # 2. Confidentialité : seules les règles nominatives sont évaluées
        if confidentiel:
            regles = [r for r in regles if r.nominative]
            if not regles:
                return Decision(False, "ressource confidentielle : accès nominatif requis", True)

        # 3. Première règle qui autorise
        for r in regles:
            if r.fonction(sujet, ressource, contexte):
                return Decision(True, f"autorisé par {r.nom}", confidentiel)
        return Decision(False, f"refusé pour {type_res}.{action}", confidentiel)


# Registre global de l'application ; chaque application déclare ses règles
# dans son module `policies.py`, chargé par AppConfig.ready().
registre = Registre()
regle = registre.regle
verifier = registre.verifier
