"""Connexion, jetons, rafraîchissement rotatif (F-03 hors SMS et 2FA)."""
import pytest
from django.conf import settings

from apps.accounts.models import JetonRafraichissement
from apps.audit.models import EvenementSecurite, JournalConnexion

from .conftest import MOT_DE_PASSE

pytestmark = pytest.mark.django_db
COOKIE = settings.JWT["COOKIE_RAFRAICHISSEMENT"]


def _connexion(client, identifiant, mdp=MOT_DE_PASSE):
    return client.post("/api/v1/auth/connexion/", {"identifiant": identifiant, "mot_de_passe": mdp}, format="json")


def test_connexion_reussie_sans_second_facteur(client_pour, enseignant_ab, etab_a, etab_b):
    reponse = _connexion(client_pour(), "ENS@test.invalid")  # identifiant normalisé en minuscules
    assert reponse.status_code == 200
    corps = reponse.json()
    assert corps["etape"] == "connecte" and corps["acces"]
    assert {e["uuid"] for e in corps["utilisateur"]["etablissements"]} == {str(etab_a.uuid), str(etab_b.uuid)}
    assert corps["utilisateur"]["etablissements"][0]["roles"] == ["ENSEIGNANT"]
    assert reponse.cookies[COOKIE]["httponly"]
    assert JournalConnexion.objects.filter(utilisateur_id=enseignant_ab.id, succes=True).exists()


def test_echec_message_generique(client_pour, admin_a):
    mauvais_mdp = _connexion(client_pour(), "ae.a@test.invalid", "faux")
    inconnu = _connexion(client_pour(), "personne@test.invalid", "faux")
    assert mauvais_mdp.status_code == inconnu.status_code == 401
    assert mauvais_mdp.json() == inconnu.json()
    assert JournalConnexion.objects.filter(succes=False).count() == 2


def test_compte_desactive_refuse(client_pour, admin_a):
    admin_a.is_active = False
    admin_a.save()
    assert _connexion(client_pour(), "ae.a@test.invalid").status_code == 401


def test_jeton_d_acces_exige(client_pour):
    assert client_pour().get("/api/v1/moi/").status_code == 401


def test_jeton_falsifie_refuse(client_pour):
    client = client_pour()
    client.credentials(HTTP_AUTHORIZATION="Bearer eyJhbGciOiJIUzI1NiJ9.e30.signature-fausse")
    assert client.get("/api/v1/moi/").status_code == 401


def test_rafraichissement_rotatif_et_detection_de_reutilisation(client_pour, enseignant_ab):
    client = client_pour()
    _connexion(client, "ens@test.invalid")
    ancien = client.cookies[COOKIE].value

    premier = client.post("/api/v1/auth/rafraichir/")
    assert premier.status_code == 200 and premier.json()["acces"]
    assert client.cookies[COOKIE].value != ancien

    # Rejeu de l'ancien jeton : refus, révocation de toute la famille, événement critique.
    voleur = client_pour()
    voleur.cookies[COOKIE] = ancien
    assert voleur.post("/api/v1/auth/rafraichir/").status_code == 401
    assert not JetonRafraichissement.objects.filter(utilisateur=enseignant_ab, revoque_le__isnull=True).exists()
    assert EvenementSecurite.objects.filter(type_evenement="JETON_REUTILISE").exists()
    assert client.post("/api/v1/auth/rafraichir/").status_code == 401


def test_deconnexion_revoque(client_pour, enseignant_ab):
    client = client_pour()
    _connexion(client, "ens@test.invalid")
    assert client.post("/api/v1/auth/deconnexion/").status_code == 204
    assert not JetonRafraichissement.objects.filter(utilisateur=enseignant_ab, revoque_le__isnull=True).exists()


def test_mot_de_passe_hache_argon2_en_configuration_reelle():
    from config.settings import base

    assert base.PASSWORD_HASHERS[0].endswith("Argon2PasswordHasher")
