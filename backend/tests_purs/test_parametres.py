import pytest

from apps.institutions import parametres as p


def test_valeurs_par_defaut():
    effectifs = p.valeurs_effectives({})
    assert effectifs["validation.delai_jours"] == 7
    assert effectifs["copies.conservation_mois"] is None  # AMB-20 : aucune purge sans valeur explicite


def test_valeur_enregistree_prioritaire():
    assert p.valeurs_effectives({"validation.delai_jours": 14})["validation.delai_jours"] == 14


@pytest.mark.parametrize("cle,valeur", [
    ("fichier.taille_max_mo", 0),
    ("fichier.taille_max_mo", 5000),
    ("fichier.taille_max_mo", 2.5),
    ("fichier.taille_max_mo", True),
    ("ia.active", "oui"),
    ("partage.politique_defaut", "PUBLIC"),
    ("cle.inconnue", 1),
])
def test_valeurs_refusees(cle, valeur):
    with pytest.raises(p.ParametreInvalide):
        p.valider(cle, valeur)


def test_valeurs_acceptees():
    assert p.valider("fichier.taille_max_mo", 250) == 250
    assert p.valider("correction.seuil_arbitrage", 3) == 3.0
    assert p.valider("ia.active", True) is True
    assert p.valider("partage.politique_defaut", "OUVERTE") == "OUVERTE"
