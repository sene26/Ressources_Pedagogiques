"""Isolation stricte entre établissements (EP-01, PM §4, PM §18)."""
import pytest
from django.db import connection

from apps.audit.models import EvenementSecurite
from apps.core import tenant
from apps.institutions.models import ParametreInstitutionnel

pytestmark = pytest.mark.django_db


def test_requete_orm_sans_contexte_leve_une_exception(etab_a):
    with pytest.raises(tenant.ContexteEtablissementAbsent):
        list(ParametreInstitutionnel.objects.all())


def test_gestionnaire_filtre_sur_l_etablissement_actif(etab_a, etab_b):
    with tenant.contexte_etablissement(etab_a.id):
        ParametreInstitutionnel.objects.create(cle="validation.delai_jours", valeur=10)
    with tenant.contexte_etablissement(etab_b.id):
        ParametreInstitutionnel.objects.create(cle="validation.delai_jours", valeur=20)
        assert list(ParametreInstitutionnel.objects.values_list("valeur", flat=True)) == [20]
    with tenant.contexte_etablissement(etab_a.id):
        assert list(ParametreInstitutionnel.objects.values_list("valeur", flat=True)) == [10]


def test_ecriture_dans_un_autre_etablissement_refusee(etab_a, etab_b):
    with tenant.contexte_etablissement(etab_a.id):
        param = ParametreInstitutionnel.objects.create(cle="ia.active", valeur=False)
    with tenant.contexte_etablissement(etab_b.id):
        param.valeur = True
        with pytest.raises(tenant.EtablissementIncoherent):
            param.save()
        with pytest.raises(tenant.EtablissementIncoherent):
            ParametreInstitutionnel(cle="ia.active", valeur=True, etablissement_id=etab_a.id).save()


def test_etablissement_d_un_objet_immuable(etab_a, etab_b):
    with tenant.contexte_etablissement(etab_a.id):
        param = ParametreInstitutionnel.objects.create(cle="ia.active", valeur=False)
    with tenant.acces_tous_etablissements("test"):
        param = ParametreInstitutionnel.all_tenants.get(pk=param.pk)
        param.etablissement_id = etab_b.id
        with pytest.raises(tenant.EtablissementIncoherent):
            param.save()


def test_api_en_tete_absent_refuse(client_pour, admin_a):
    reponse = client_pour(admin_a).get("/api/v1/parametres/")
    assert reponse.status_code == 400


def test_api_etablissement_non_membre_refuse_et_journalise(client_pour, admin_a, etab_b):
    reponse = client_pour(admin_a, etab_b).get("/api/v1/parametres/")
    assert reponse.status_code == 403
    assert EvenementSecurite.objects.filter(type_evenement="TENANT_INCOHERENT", utilisateur_id=admin_a.id).exists()


def test_api_ne_renvoie_que_les_parametres_de_l_etablissement_actif(client_pour, admin_a, admin_b, etab_a, etab_b):
    client_pour(admin_b, etab_b).put("/api/v1/parametres/validation.delai_jours/", {"valeur": 30}, format="json")
    reponse = client_pour(admin_a, etab_a).get("/api/v1/parametres/")
    assert reponse.status_code == 200
    delai = next(p for p in reponse.json() if p["cle"] == "validation.delai_jours")
    assert delai["valeur"] == 7 and delai["personnalise"] is False


def test_vacataire_change_d_etablissement_sans_nouveau_compte(client_pour, enseignant_ab, etab_a, etab_b):
    """EP-02 : un compte unique, deux contextes."""
    assert client_pour(enseignant_ab, etab_a).get("/api/v1/parametres/").status_code == 200
    assert client_pour(enseignant_ab, etab_b).get("/api/v1/parametres/").status_code == 200


def test_contexte_reinitialise_apres_chaque_requete(client_pour, admin_a, etab_a):
    client_pour(admin_a, etab_a).get("/api/v1/parametres/")
    assert tenant.etablissement_courant() is None


def test_moteur_est_innodb_utf8mb4():
    """Les tests tournent bien sur MariaDB (et non SQLite)."""
    assert connection.vendor == "mysql"
    with connection.cursor() as c:
        c.execute("SELECT VERSION(), @@character_set_database")
        version, charset = c.fetchone()
    assert "MariaDB" in version
    assert charset == "utf8mb4"
