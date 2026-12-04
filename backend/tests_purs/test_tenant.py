"""Contexte d'établissement — exécutable sans Django ni base."""
import asyncio
import threading

import pytest

from apps.core import tenant


def test_sans_contexte_aucun_etablissement():
    assert tenant.etablissement_courant() is None
    with pytest.raises(tenant.ContexteEtablissementAbsent):
        tenant.exiger_etablissement()


def test_contexte_imbrique_restaure():
    with tenant.contexte_etablissement(1):
        assert tenant.exiger_etablissement() == 1
        with tenant.contexte_etablissement(2):
            assert tenant.exiger_etablissement() == 2
        assert tenant.exiger_etablissement() == 1
    assert tenant.etablissement_courant() is None


def test_contexte_restaure_apres_exception():
    with pytest.raises(RuntimeError):
        with tenant.contexte_etablissement(5):
            raise RuntimeError("échec métier")
    assert tenant.etablissement_courant() is None


@pytest.mark.parametrize("valeur", [0, -1, None, "3"])
def test_identifiant_invalide_refuse(valeur):
    with pytest.raises(ValueError):
        with tenant.contexte_etablissement(valeur):
            pass


def test_isolation_entre_fils_d_execution():
    """Deux requêtes servies en parallèle ne partagent jamais leur établissement."""
    vus = {}

    def travail(etab):
        with tenant.contexte_etablissement(etab):
            barriere.wait()
            vus[etab] = tenant.exiger_etablissement()

    barriere = threading.Barrier(2)
    fils = [threading.Thread(target=travail, args=(e,)) for e in (10, 20)]
    for f in fils:
        f.start()
    for f in fils:
        f.join()
    assert vus == {10: 10, 20: 20}


def test_isolation_entre_taches_asynchrones():
    async def travail(etab):
        with tenant.contexte_etablissement(etab):
            await asyncio.sleep(0.01)
            return tenant.exiger_etablissement()

    async def principal():
        return await asyncio.gather(travail(1), travail(2), travail(3))

    assert asyncio.run(principal()) == [1, 2, 3]


def test_acces_global_exige_un_motif():
    with pytest.raises(ValueError):
        with tenant.acces_tous_etablissements("  "):
            pass
    with tenant.acces_tous_etablissements("réconciliation de l'index"):
        assert tenant.acces_global_actif()
    assert not tenant.acces_global_actif()
