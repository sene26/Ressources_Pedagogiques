import pytest
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


def test_sante():
    reponse = APIClient().get("/api/v1/sante/")
    assert reponse.status_code == 200
    assert reponse.json() == {"api": "ok", "base": "ok", "mariadb": True}


def test_schema_openapi_genere(client_pour, admin_plateforme):
    reponse = client_pour(admin_plateforme).get("/api/v1/schema/", HTTP_ACCEPT="application/vnd.oai.openapi+json")
    assert reponse.status_code == 200
    chemins = reponse.json()["paths"]
    for chemin in ["/api/v1/auth/connexion/", "/api/v1/etablissements/", "/api/v1/parametres/", "/api/v1/moi/"]:
        assert chemin in chemins
