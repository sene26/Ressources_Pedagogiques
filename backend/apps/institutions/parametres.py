"""Catalogue des paramètres institutionnels (architecture/05 §5).

Seules ces clés existent ; chacune a un type, une valeur par défaut de la plateforme et
des bornes. Une clé sans valeur par défaut (ex. durée de conservation des copies,
AMB-20) n'a aucun effet tant que l'établissement ne l'a pas renseignée.
Module sans dépendance à Django : testable isolément.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class DefinitionParametre:
    cle: str
    libelle: str
    type: type
    defaut: Any
    minimum: float | None = None
    maximum: float | None = None
    choix: tuple[str, ...] | None = None


CATALOGUE: dict[str, DefinitionParametre] = {
    d.cle: d
    for d in [
        DefinitionParametre("fichier.taille_max_mo", "Taille maximale d'un fichier (Mo)", int, 100, 1, 2048),
        DefinitionParametre("validation.delai_jours", "Délai de traitement d'une validation (jours)", int, 7, 1, 90),
        DefinitionParametre("catalogue.pages_apercu", "Pages d'aperçu gratuit", int, 2, 0, 20),
        DefinitionParametre("correction.seuil_arbitrage", "Seuil d'arbitrage par défaut (points)", float, 2.0, 0, 100),
        DefinitionParametre("correction.delai_revision_jours", "Délai de demande de révision (jours)", int, 7, 1, 60),
        DefinitionParametre("copies.conservation_mois", "Durée de conservation des copies (mois)", int, None, 1, 600),
        DefinitionParametre("partage.politique_defaut", "Politique de partage par défaut", str, "ETABLISSEMENT",
                            choix=("PRIVE", "ETABLISSEMENT", "OUVERTE")),
        DefinitionParametre("ia.active", "Assistance IA activée", bool, False),
        DefinitionParametre("langue.defaut", "Langue par défaut", str, "fr", choix=("fr", "en")),
    ]
}


class ParametreInvalide(ValueError):
    pass


def valider(cle: str, valeur: Any) -> Any:
    """Contrôle et normalise une valeur ; lève ParametreInvalide."""
    definition = CATALOGUE.get(cle)
    if definition is None:
        raise ParametreInvalide(f"Paramètre inconnu : {cle}")
    if definition.type is bool:
        if not isinstance(valeur, bool):
            raise ParametreInvalide(f"{cle} : booléen attendu")
        return valeur
    if definition.type in (int, float):
        if isinstance(valeur, bool) or not isinstance(valeur, (int, float)):
            raise ParametreInvalide(f"{cle} : nombre attendu")
        if definition.type is int and int(valeur) != valeur:
            raise ParametreInvalide(f"{cle} : entier attendu")
        valeur = definition.type(valeur)
        if definition.minimum is not None and valeur < definition.minimum:
            raise ParametreInvalide(f"{cle} : minimum {definition.minimum}")
        if definition.maximum is not None and valeur > definition.maximum:
            raise ParametreInvalide(f"{cle} : maximum {definition.maximum}")
        return valeur
    if not isinstance(valeur, str):
        raise ParametreInvalide(f"{cle} : texte attendu")
    if definition.choix and valeur not in definition.choix:
        raise ParametreInvalide(f"{cle} : valeur parmi {', '.join(definition.choix)}")
    return valeur


def valeurs_effectives(enregistrees: dict[str, Any]) -> dict[str, Any]:
    """Fusionne les valeurs de l'établissement et les valeurs par défaut de la plateforme."""
    return {cle: enregistrees.get(cle, d.defaut) for cle, d in CATALOGUE.items()}
