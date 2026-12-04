"""Gestion des établissements et des paramètres (F-01 partiel, EP-04) et permissions serveur."""
import pytest

from apps.audit.models import JournalAudit
from apps.institutions.models import Etablissement

pytestmark = pytest.mark.django_db


def _donnees(referentiel, code="NOUV"):
    return {"nom": "Nouvel établissement fictif", "code_officiel": code, "type_etablissement": "LYCEE",
            "region": referentiel["region"].id, "devise": "xof"}


def test_seul_l_admin_plateforme_cree_un_etablissement(client_pour, referentiel, admin_plateforme, admin_a):
    assert client_pour(admin_a).post("/api/v1/etablissements/", _donnees(referentiel), format="json").status_code == 403
    reponse = client_pour(admin_plateforme).post("/api/v1/etablissements/", _donnees(referentiel), format="json")
    assert reponse.status_code == 201
    assert reponse.json()["devise"] == "XOF"
    assert JournalAudit.objects.filter(action="etablissement.creer").count() == 1


def test_liste_restreinte_aux_appartenances(client_pour, admin_a, etab_a, etab_b, admin_plateforme):
    uuids = {e["uuid"] for e in client_pour(admin_a).get("/api/v1/etablissements/").json()["results"]}
    assert uuids == {str(etab_a.uuid)}
    tous = {e["uuid"] for e in client_pour(admin_plateforme).get("/api/v1/etablissements/").json()["results"]}
    assert {str(etab_a.uuid), str(etab_b.uuid)} <= tous


def test_detail_d_un_autre_etablissement_introuvable(client_pour, admin_a, etab_b):
    assert client_pour(admin_a).get(f"/api/v1/etablissements/{etab_b.uuid}/").status_code == 404


def test_admin_etablissement_modifie_le_sien_seulement(client_pour, admin_a, enseignant_ab, etab_a):
    url = f"/api/v1/etablissements/{etab_a.uuid}/"
    assert client_pour(enseignant_ab).patch(url, {"sigle": "X"}, format="json").status_code == 403
    assert client_pour(admin_a).patch(url, {"sigle": "LFA"}, format="json").status_code == 200
    etab_a.refresh_from_db()
    assert etab_a.sigle == "LFA"


def test_parametre_modifiable_par_l_admin_etablissement_seulement(client_pour, admin_a, enseignant_ab, etab_a):
    url = "/api/v1/parametres/validation.delai_jours/"
    assert client_pour(enseignant_ab, etab_a).put(url, {"valeur": 10}, format="json").status_code == 403
    reponse = client_pour(admin_a, etab_a).put(url, {"valeur": 10}, format="json")
    assert reponse.status_code == 200 and reponse.json()["valeur"] == 10
    entree = JournalAudit.objects.get(action="parametre.modifier")
    assert entree.etablissement_id == etab_a.id
    assert entree.details == {"cle": "validation.delai_jours", "avant": None, "apres": 10}


def test_parametre_valeur_invalide(client_pour, admin_a, etab_a):
    reponse = client_pour(admin_a, etab_a).put("/api/v1/parametres/fichier.taille_max_mo/", {"valeur": 99999}, format="json")
    assert reponse.status_code == 400
    assert client_pour(admin_a, etab_a).put("/api/v1/parametres/inconnu/", {"valeur": 1}, format="json").status_code == 404


def test_etablissement_inactif_inaccessible(client_pour, admin_a, etab_a):
    Etablissement.objects.filter(pk=etab_a.pk).update(actif=False)
    assert client_pour(admin_a, etab_a).get("/api/v1/parametres/").status_code == 403
