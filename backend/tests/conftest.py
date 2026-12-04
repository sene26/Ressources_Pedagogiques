"""Fixtures des tests d'intégration (exécutés sur MariaDB, PM §9). Données 100 % fictives."""
import pytest
from django.core.cache import cache
from rest_framework.test import APIClient

from apps.accounts import jetons
from apps.accounts.models import AffectationRole, AppartenanceEtablissement, Role, Utilisateur
from apps.institutions.models import Etablissement, Pays, Region, TypeEtablissement

MOT_DE_PASSE = "Mot-de-passe-fictif-2026"


@pytest.fixture(autouse=True)
def vider_cache():
    """Les compteurs de limitation de débit ne doivent pas fuir d'un test à l'autre."""
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def referentiel(db):
    sn = Pays.objects.create(code_iso="SN", nom="Sénégal")
    region = Region.objects.create(pays=sn, code="TH", nom="Thiès")
    type_lycee = TypeEtablissement.objects.create(code="LYCEE", libelle="Lycée", ordre_enseignement="SECONDAIRE")
    return {"pays": sn, "region": region, "type": type_lycee}


def _etab(referentiel, code, nom):
    return Etablissement.objects.create(
        nom=nom, code_officiel=code, region=referentiel["region"], type_etablissement=referentiel["type"]
    )


@pytest.fixture
def etab_a(referentiel):
    return _etab(referentiel, "T-A", "Établissement fictif A")


@pytest.fixture
def etab_b(referentiel):
    return _etab(referentiel, "T-B", "Établissement fictif B")


def creer_utilisateur(identifiant, *, roles=(), admin_plateforme=False):
    """roles : itérable de (etablissement, code_role)."""
    user = Utilisateur.objects.create_user(identifiant, MOT_DE_PASSE, nom="Fictif", prenoms=identifiant.split("@")[0],
                                           is_platform_admin=admin_plateforme)
    for etab, code in roles:
        AppartenanceEtablissement.objects.get_or_create(utilisateur=user, etablissement=etab)
        AffectationRole.objects.create(utilisateur=user, role=Role.objects.get(code=code), etablissement=etab)
    return user


@pytest.fixture
def admin_plateforme(db):
    return creer_utilisateur("ap@test.invalid", admin_plateforme=True)


@pytest.fixture
def admin_a(etab_a):
    return creer_utilisateur("ae.a@test.invalid", roles=[(etab_a, "ADMIN_ETAB")])


@pytest.fixture
def admin_b(etab_b):
    return creer_utilisateur("ae.b@test.invalid", roles=[(etab_b, "ADMIN_ETAB")])


@pytest.fixture
def enseignant_ab(etab_a, etab_b):
    return creer_utilisateur("ens@test.invalid", roles=[(etab_a, "ENSEIGNANT"), (etab_b, "ENSEIGNANT")])


@pytest.fixture
def client_pour():
    def fabriquer(utilisateur=None, etablissement=None):
        client = APIClient()
        if utilisateur is not None:
            client.credentials(HTTP_AUTHORIZATION=f"Bearer {jetons.emettre_acces(utilisateur)}")
        if etablissement is not None:
            client.defaults["HTTP_X_ETABLISSEMENT"] = str(etablissement.uuid)
        return client

    return fabriquer
