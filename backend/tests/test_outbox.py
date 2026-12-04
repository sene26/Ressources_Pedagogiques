"""Outbox transactionnelle (architecture §6.2) et tâches liées à un établissement."""
import pytest
from celery import shared_task
from django.db import transaction

from apps.core import outbox, tenant
from apps.core.models import OutboxEvenement
from apps.core.tasks import TacheEtablissement
from apps.institutions.models import ParametreInstitutionnel

pytestmark = pytest.mark.django_db


@pytest.fixture
def consommateurs():
    sauvegarde = dict(outbox._consommateurs)
    outbox._consommateurs.clear()
    yield outbox._consommateurs
    outbox._consommateurs.clear()
    outbox._consommateurs.update(sauvegarde)


def test_evenement_annule_avec_la_transaction_metier(etab_a):
    with tenant.contexte_etablissement(etab_a.id):
        with pytest.raises(RuntimeError):
            with transaction.atomic():
                param = ParametreInstitutionnel.objects.create(cle="ia.active", valeur=True)
                outbox.publier("parametre.modifie", param)
                raise RuntimeError("échec métier")
    assert OutboxEvenement.objects.count() == 0


def test_traitement_et_reessai(etab_a, consommateurs):
    recus, echecs = [], {"n": 0}

    def consommateur(evt):
        if echecs["n"] == 0:
            echecs["n"] += 1
            raise ConnectionError("index indisponible")
        recus.append(evt.agregat_id)

    outbox.abonner("parametre.modifie", consommateur)
    with tenant.contexte_etablissement(etab_a.id):
        param = ParametreInstitutionnel.objects.create(cle="ia.active", valeur=True)
        evt = outbox.publier("parametre.modifie", param)
    assert evt.etablissement_id == etab_a.id

    assert outbox.traiter_lot() == 0  # premier essai en échec, conservé
    evt.refresh_from_db()
    assert evt.tentatives == 1 and "index indisponible" in evt.derniere_erreur and evt.traite_le is None

    assert outbox.traiter_lot() == 1
    evt.refresh_from_db()
    assert evt.traite_le is not None and recus == [param.pk]


@shared_task(base=TacheEtablissement, name="tests.tache_etablissement")
def tache_etablissement(**kwargs):
    return tenant.exiger_etablissement()


def test_tache_sans_etablissement_refusee():
    with pytest.raises(tenant.ContexteEtablissementAbsent):
        tache_etablissement()
    assert tache_etablissement(etablissement_id=42) == 42
    assert tache_etablissement.apply(kwargs={"etablissement_id": 7}).get() == 7
    assert tenant.etablissement_courant() is None
