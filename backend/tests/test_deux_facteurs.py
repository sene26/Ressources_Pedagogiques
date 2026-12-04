"""Double authentification obligatoire pour AP, AE, valideurs et gestionnaires financiers (RG-40)."""
import pytest

from apps.accounts import totp
from apps.accounts.models import Utilisateur
from apps.audit.models import JournalAudit

from .conftest import MOT_DE_PASSE, creer_utilisateur

pytestmark = pytest.mark.django_db


def _post(client, url, donnees):
    return client.post(f"/api/v1/auth/{url}", donnees, format="json")


def _connexion(client, identifiant):
    return _post(client, "connexion/", {"identifiant": identifiant, "mot_de_passe": MOT_DE_PASSE})


def _code_courant(secret, decalage=0):
    return totp.code_pour_pas(secret, totp.pas_courant() + decalage)


def _activer(client, identifiant):
    jeton = _connexion(client, identifiant).json()["jeton_intermediaire"]
    secret = _post(client, "second-facteur/activation/", {"jeton_intermediaire": jeton}).json()["secret"]
    donnees = {"jeton_intermediaire": jeton, "code": _code_courant(secret)}
    reponse = _post(client, "second-facteur/confirmation/", donnees)
    return secret, reponse


def test_profil_sensible_sans_jeton_d_acces_avant_second_facteur(client_pour, admin_a):
    corps = _connexion(client_pour(), "ae.a@test.invalid").json()
    assert corps["etape"] == "activation_second_facteur"
    assert "acces" not in corps and corps["jeton_intermediaire"]


def test_jeton_intermediaire_ne_donne_aucun_acces(client_pour, admin_a):
    jeton = _connexion(client_pour(), "ae.a@test.invalid").json()["jeton_intermediaire"]
    client = client_pour()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {jeton}")
    assert client.get("/api/v1/moi/").status_code == 401


def test_activation_puis_connexion_en_deux_etapes(client_pour, admin_a):
    secret, reponse = _activer(client_pour(), "ae.a@test.invalid")
    assert reponse.status_code == 200
    corps = reponse.json()
    assert corps["etape"] == "connecte" and corps["acces"]
    assert len(corps["codes_secours"]) == 10
    admin_a.refresh_from_db()
    assert admin_a.totp_actif and secret not in admin_a.totp_secret  # secret stocké chiffré
    assert JournalAudit.objects.filter(action="deux_facteurs.activer").exists()

    client = client_pour()
    etape = _connexion(client, "ae.a@test.invalid").json()
    assert etape["etape"] == "second_facteur"
    mauvais = _post(client, "second-facteur/", {"jeton_intermediaire": etape["jeton_intermediaire"], "code": "000000"})
    assert mauvais.status_code == 401
    bon = _post(client, "second-facteur/", {"jeton_intermediaire": etape["jeton_intermediaire"],
                                            "code": _code_courant(secret, 1)})
    assert bon.status_code == 200 and bon.json()["acces"]


def test_code_totp_non_reutilisable(client_pour, admin_a):
    secret, _ = _activer(client_pour(), "ae.a@test.invalid")
    code = _code_courant(secret, 1)
    for attendu in (200, 401):
        jeton = _connexion(client_pour(), "ae.a@test.invalid").json()["jeton_intermediaire"]
        donnees = {"jeton_intermediaire": jeton, "code": code}
        assert _post(client_pour(), "second-facteur/", donnees).status_code == attendu


def test_code_de_secours_a_usage_unique(client_pour, admin_a):
    _, reponse = _activer(client_pour(), "ae.a@test.invalid")
    code = reponse.json()["codes_secours"][0]
    for attendu in (200, 401):
        jeton = _connexion(client_pour(), "ae.a@test.invalid").json()["jeton_intermediaire"]
        donnees = {"jeton_intermediaire": jeton, "code": code}
        assert _post(client_pour(), "second-facteur/", donnees).status_code == attendu


def test_activation_impossible_si_deja_active(client_pour, admin_a):
    _activer(client_pour(), "ae.a@test.invalid")
    jeton = _connexion(client_pour(), "ae.a@test.invalid").json()["jeton_intermediaire"]
    assert _post(client_pour(), "second-facteur/activation/", {"jeton_intermediaire": jeton}).status_code == 409


def test_admin_plateforme_et_valideur_soumis_au_second_facteur(client_pour, etab_a, admin_plateforme):
    creer_utilisateur("val@test.invalid", roles=[(etab_a, "VALIDEUR")])
    for identifiant in ("ap@test.invalid", "val@test.invalid"):
        assert _connexion(client_pour(), identifiant).json()["etape"] == "activation_second_facteur"


def test_reinitialisation_du_second_facteur_par_l_administrateur(client_pour, admin_a, etab_a):
    valideur = creer_utilisateur("val@test.invalid", roles=[(etab_a, "VALIDEUR")])
    _activer(client_pour(), "val@test.invalid")
    reponse = client_pour(admin_a, etab_a).post(f"/api/v1/comptes/{valideur.uuid}/second-facteur/reinitialiser/")
    assert reponse.status_code == 200 and reponse.json()["totp_actif"] is False
    assert Utilisateur.objects.get(pk=valideur.pk).totp_secret == ""
    assert _connexion(client_pour(), "val@test.invalid").json()["etape"] == "activation_second_facteur"
