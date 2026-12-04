"""Mot de passe oublié par e-mail (F-03)."""
import re

import pytest
from django.core import mail

from apps.accounts.models import JetonRafraichissement

from .conftest import MOT_DE_PASSE

pytestmark = pytest.mark.django_db
NOUVEAU = "Nouveau-mot-de-passe-fictif-2026"


def _demander(client, identifiant):
    return client.post("/api/v1/auth/mot-de-passe/oubli/", {"identifiant": identifiant}, format="json")


def _lien(message) -> str:
    return re.search(r"jeton=([\w-]+)", message.body).group(1)


def test_reponse_identique_compte_existant_ou_non(client_pour, enseignant_ab):
    existant = _demander(client_pour(), "ens@test.invalid")
    inconnu = _demander(client_pour(), "personne@test.invalid")
    assert existant.status_code == inconnu.status_code == 202
    assert existant.json() == inconnu.json()
    assert len(mail.outbox) == 1 and mail.outbox[0].to == ["ens@test.invalid"]


def test_reinitialisation_complete(client_pour, enseignant_ab):
    client = client_pour()
    client.post("/api/v1/auth/connexion/", {"identifiant": "ens@test.invalid", "mot_de_passe": MOT_DE_PASSE},
                format="json")
    _demander(client_pour(), "ens@test.invalid")
    jeton = _lien(mail.outbox[0])
    reponse = client_pour().post("/api/v1/auth/mot-de-passe/reinitialiser/",
                                 {"jeton": jeton, "mot_de_passe": NOUVEAU}, format="json")
    assert reponse.status_code == 200
    enseignant_ab.refresh_from_db()
    assert enseignant_ab.check_password(NOUVEAU)
    # Toutes les sessions ouvertes sont fermées
    assert not JetonRafraichissement.objects.filter(utilisateur=enseignant_ab, revoque_le__isnull=True).exists()
    # Le lien est à usage unique
    rejoue = client_pour().post("/api/v1/auth/mot-de-passe/reinitialiser/",
                                {"jeton": jeton, "mot_de_passe": NOUVEAU + "x"}, format="json")
    assert rejoue.status_code == 400


def test_nouvelle_demande_invalide_l_ancien_lien(client_pour, enseignant_ab):
    _demander(client_pour(), "ens@test.invalid")
    _demander(client_pour(), "ens@test.invalid")
    ancien = _lien(mail.outbox[0])
    reponse = client_pour().post("/api/v1/auth/mot-de-passe/reinitialiser/",
                                 {"jeton": ancien, "mot_de_passe": NOUVEAU}, format="json")
    assert reponse.status_code == 400


def test_mot_de_passe_faible_refuse(client_pour, enseignant_ab):
    _demander(client_pour(), "ens@test.invalid")
    reponse = client_pour().post("/api/v1/auth/mot-de-passe/reinitialiser/",
                                 {"jeton": _lien(mail.outbox[0]), "mot_de_passe": "12345678"}, format="json")
    assert reponse.status_code == 400 and reponse.json()["mot_de_passe"]
    enseignant_ab.refresh_from_db()
    assert enseignant_ab.check_password(MOT_DE_PASSE)


def test_jeton_inconnu(client_pour):
    reponse = client_pour().post("/api/v1/auth/mot-de-passe/reinitialiser/",
                                 {"jeton": "inexistant", "mot_de_passe": NOUVEAU}, format="json")
    assert reponse.status_code == 400
