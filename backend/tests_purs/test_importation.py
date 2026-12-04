import io
from datetime import date

import pytest

from apps.accounts import importation as imp

ROLES = {"ENSEIGNANT", "APPRENANT", "VALIDEUR", "ADMIN_ETAB"}


def test_csv_point_virgule_entetes_accentues():
    contenu = (
        "Identifiant;Nom;Prénoms;Rôles;Date de naissance\n"
        "A.Diallo@Demo.SN;Diallo;Aïssatou;ENSEIGNANT|valideur;1990-05-12\n"
    )
    lignes = imp.valider(imp.lire_csv(contenu.encode("utf-8")), ROLES)
    assert len(lignes) == 1 and lignes[0].valide
    d = lignes[0].donnees
    assert d["identifiant"] == "a.diallo@demo.sn"
    assert d["prenoms"] == "Aïssatou"
    assert d["roles"] == ["ENSEIGNANT", "VALIDEUR"]
    assert d["date_naissance"] == date(1990, 5, 12)


def test_csv_virgule_et_bom_excel():
    contenu = "﻿identifiant,nom,prenoms\n+221 77 000 00 01,Ndiaye,Moussa\n"
    lignes = imp.valider(imp.lire_csv(contenu.encode("utf-8")), ROLES)
    assert lignes[0].valide and lignes[0].donnees["identifiant"] == "+221770000001"


def test_csv_windows_1252():
    contenu = "identifiant;nom;prenoms\nx@demo.sn;Faye;Thérèse\n".encode("cp1252")
    assert imp.valider(imp.lire_csv(contenu), ROLES)[0].donnees["prenoms"] == "Thérèse"


def test_erreurs_detaillees_par_ligne():
    contenu = (
        "identifiant;nom;prenoms;roles;date_naissance\n"
        "a@demo.sn;Sow;Awa;;\n"
        "a@demo.sn;Sow;Awa;;\n"                       # doublon
        "pas-un-identifiant;Ba;;ADMIN_PLATEFORME;\n"  # identifiant, prénoms, rôle
        ";;;;31/02/2001\n"                            # vide + date impossible
        "\n"                                          # ligne vide ignorée
        "b@demo.sn;Kane;Ali;;12/03/2008\n"
    )
    lignes = imp.valider(imp.lire_csv(contenu.encode()), ROLES)
    par_numero = {li.numero: li for li in lignes}
    assert par_numero[2].valide
    assert "double" in par_numero[3].erreurs[0]
    assert any("identifiant invalide" in e for e in par_numero[4].erreurs)
    assert any("prénoms" in e for e in par_numero[4].erreurs)
    assert any("ADMIN_PLATEFORME" in e for e in par_numero[4].erreurs)
    assert any("date" in e for e in par_numero[5].erreurs)
    assert 6 not in par_numero
    assert par_numero[7].valide and par_numero[7].donnees["date_naissance"] == date(2008, 3, 12)


def test_colonnes_obligatoires_absentes():
    with pytest.raises(imp.FichierInvalide, match="prenoms"):
        imp.lire_csv(b"identifiant;nom\na@b.sn;X\n")


def test_limite_de_lignes():
    contenu = "identifiant;nom;prenoms\n" + "".join(f"u{i}@demo.sn;N;P\n" for i in range(11))
    with pytest.raises(imp.FichierInvalide, match="Trop de lignes"):
        imp.valider(imp.lire_csv(contenu.encode()), ROLES, max_lignes=10)


def test_excel():
    openpyxl = pytest.importorskip("openpyxl")
    classeur = openpyxl.Workbook()
    feuille = classeur.active
    feuille.append(["Identifiant", "Nom", "Prénoms", "Rôles", "Date de naissance", "Matricule"])
    feuille.append([221770000002, "Gueye", "Fatou", "APPRENANT", date(2009, 1, 2), "M-001"])
    feuille.append(["c@demo.sn", "Diop", "Cheikh", "ENSEIGNANT", None, None])
    tampon = io.BytesIO()
    classeur.save(tampon)
    lignes = imp.valider(imp.lire_xlsx(tampon.getvalue()), ROLES)
    assert [li.valide for li in lignes] == [True, True]
    assert lignes[0].donnees["identifiant"] == "221770000002"
    assert lignes[0].donnees["date_naissance"] == date(2009, 1, 2)
    assert lignes[0].donnees["matricule"] == "M-001"


def test_excel_illisible():
    with pytest.raises(imp.FichierInvalide):
        imp.lire_xlsx(b"ceci n'est pas un classeur")
