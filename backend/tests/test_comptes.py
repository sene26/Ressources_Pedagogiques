"""Gestion des comptes par l'administrateur d'établissement et import CSV/Excel (F-02)."""
import io

import pytest
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.accounts.models import AffectationRole, AppartenanceEtablissement, Utilisateur
from apps.audit.models import JournalAudit

pytestmark = pytest.mark.django_db


def _creer(client, **donnees):
    corps = {"identifiant": "nouvelle@test.invalid", "nom": "Faye", "prenoms": "Khady", "roles": ["ENSEIGNANT"]}
    corps.update(donnees)
    return client.post("/api/v1/comptes/", corps, format="json")


def test_creation_et_lien_d_activation(client_pour, admin_a, etab_a, django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        reponse = _creer(client_pour(admin_a, etab_a))
    assert reponse.status_code == 201
    corps = reponse.json()
    assert corps["roles"] == ["ENSEIGNANT"] and corps["compte_active"] is False
    assert len(mail.outbox) == 1 and "activation" in mail.outbox[0].subject.lower()
    assert JournalAudit.objects.filter(action="compte.creer", etablissement_id=etab_a.id).exists()


def test_rattachement_d_un_compte_existant_sans_le_modifier(client_pour, admin_b, etab_b, admin_a):
    """RG-04 : un vacataire garde un compte unique."""
    reponse = _creer(client_pour(admin_b, etab_b), identifiant="ae.a@test.invalid", nom="Autre", prenoms="Nom")
    assert reponse.status_code == 200
    admin_a.refresh_from_db()
    assert admin_a.nom == "Fictif"
    assert AppartenanceEtablissement.objects.filter(utilisateur=admin_a).count() == 2
    assert Utilisateur.objects.filter(identifiant="ae.a@test.invalid").count() == 1


def test_seul_l_administrateur_d_etablissement_gere_les_comptes(client_pour, enseignant_ab, etab_a):
    client = client_pour(enseignant_ab, etab_a)
    assert client.get("/api/v1/comptes/").status_code == 403
    assert _creer(client).status_code == 403


def test_isolation_des_comptes(client_pour, admin_a, admin_b, etab_a):
    liste = client_pour(admin_a, etab_a).get("/api/v1/comptes/").json()["results"]
    assert "ae.b@test.invalid" not in {c["identifiant"] for c in liste}
    assert client_pour(admin_a, etab_a).get(f"/api/v1/comptes/{admin_b.uuid}/").status_code == 404


def test_role_plateforme_non_attribuable(client_pour, admin_a, etab_a):
    reponse = _creer(client_pour(admin_a, etab_a), roles=["ADMIN_PLATEFORME"])
    assert reponse.status_code == 400
    assert not Utilisateur.objects.filter(identifiant="nouvelle@test.invalid").exists()


def test_modification_des_roles(client_pour, admin_a, enseignant_ab, etab_a, etab_b):
    url = f"/api/v1/comptes/{enseignant_ab.uuid}/roles/"
    reponse = client_pour(admin_a, etab_a).put(url, {"roles": ["valideur", "ENSEIGNANT"]}, format="json")
    assert reponse.status_code == 200 and reponse.json()["roles"] == ["ENSEIGNANT", "VALIDEUR"]
    # Les rôles dans l'autre établissement ne sont pas touchés
    assert AffectationRole.objects.filter(utilisateur=enseignant_ab, etablissement=etab_b).count() == 1
    assert client_pour(admin_a, etab_a).put(url, {"roles": []}, format="json").json()["roles"] == []
    entree = JournalAudit.objects.filter(action="compte.roles").latest("id")
    assert entree.details == {"avant": ["ENSEIGNANT", "VALIDEUR"], "apres": []}


def test_l_administrateur_ne_retire_pas_son_propre_role(client_pour, admin_a, etab_a):
    reponse = client_pour(admin_a, etab_a).put(f"/api/v1/comptes/{admin_a.uuid}/roles/", {"roles": []}, format="json")
    assert reponse.status_code == 400


def test_suspension_coupe_l_acces_a_l_etablissement(client_pour, admin_a, enseignant_ab, etab_a, etab_b):
    reponse = client_pour(admin_a, etab_a).patch(f"/api/v1/comptes/{enseignant_ab.uuid}/", {"statut": "SUSPENDUE"},
                                                 format="json")
    assert reponse.status_code == 200
    assert client_pour(enseignant_ab, etab_a).get("/api/v1/parametres/").status_code == 403
    assert client_pour(enseignant_ab, etab_b).get("/api/v1/parametres/").status_code == 200


def test_auto_suspension_refusee(client_pour, admin_a, etab_a):
    reponse = client_pour(admin_a, etab_a).patch(f"/api/v1/comptes/{admin_a.uuid}/", {"statut": "SUSPENDUE"},
                                                 format="json")
    assert reponse.status_code == 400


CSV = (
    "identifiant;nom;prenoms;roles;matricule\n"
    "eleve1@test.invalid;Sarr;Moussa;APPRENANT;M1\n"
    "ens@test.invalid;Fictif;ens;ENSEIGNANT;\n"
    "invalide;X;;APPRENANT;\n"
)


def _importer(client, simulation, contenu=CSV, nom="comptes.csv"):
    fichier = SimpleUploadedFile(nom, contenu.encode() if isinstance(contenu, str) else contenu)
    return client.post("/api/v1/comptes/import/", {"fichier": fichier, "simulation": simulation}, format="multipart")


def test_import_simulation_n_ecrit_rien(client_pour, admin_a, etab_a, enseignant_ab):
    rapport = _importer(client_pour(admin_a, etab_a), "true").json()
    assert rapport == {"simulation": True, "total": 3, "crees": 1, "rattaches": 1,
                       "erreurs": [{"ligne": 4, "messages": rapport["erreurs"][0]["messages"]}]}
    assert not Utilisateur.objects.filter(identifiant="eleve1@test.invalid").exists()
    assert not JournalAudit.objects.filter(action__startswith="compte.").exists()


def test_import_reel(client_pour, admin_a, etab_a, enseignant_ab):
    rapport = _importer(client_pour(admin_a, etab_a), "false").json()
    assert (rapport["crees"], rapport["rattaches"], len(rapport["erreurs"])) == (1, 1, 1)
    eleve = Utilisateur.objects.get(identifiant="eleve1@test.invalid")
    assert AppartenanceEtablissement.objects.get(utilisateur=eleve, etablissement=etab_a).matricule == "M1"
    assert AffectationRole.objects.filter(utilisateur=eleve, role__code="APPRENANT", etablissement=etab_a).exists()
    assert JournalAudit.objects.filter(action="compte.importer").exists()


def test_import_excel(client_pour, admin_a, etab_a):
    openpyxl = pytest.importorskip("openpyxl")
    classeur = openpyxl.Workbook()
    classeur.active.append(["Identifiant", "Nom", "Prénoms", "Rôles"])
    classeur.active.append(["eleve2@test.invalid", "Ba", "Aminata", "APPRENANT"])
    tampon = io.BytesIO()
    classeur.save(tampon)
    rapport = _importer(client_pour(admin_a, etab_a), "false", tampon.getvalue(), "comptes.xlsx").json()
    assert rapport["crees"] == 1


def test_import_fichier_refuse(client_pour, admin_a, etab_a):
    client = client_pour(admin_a, etab_a)
    assert _importer(client, "true", "nom;prenoms\nA;B\n").status_code == 400
    assert _importer(client, "true", "x", "comptes.pdf").status_code == 400
