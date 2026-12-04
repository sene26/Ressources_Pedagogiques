from apps.audit.chaine import GENESE, calculer_empreinte, verifier_chaine


def _construire(n):
    entrees, precedente = [], GENESE
    for i in range(n):
        champs = {"action": "document.consulter", "objet_id": i, "details": {"note": "é"}}
        empreinte = calculer_empreinte(precedente, champs)
        entrees.append((precedente, empreinte, champs))
        precedente = empreinte
    return entrees


def test_chaine_intacte():
    assert verifier_chaine(_construire(50)) is None


def test_modification_detectee():
    entrees = _construire(10)
    prec, emp, champs = entrees[4]
    entrees[4] = (prec, emp, {**champs, "objet_id": 999})
    assert verifier_chaine(entrees) == 4


def test_suppression_detectee():
    entrees = _construire(10)
    del entrees[3]
    assert verifier_chaine(entrees) == 3


def test_empreinte_independante_de_l_ordre_des_cles():
    assert calculer_empreinte(GENESE, {"a": 1, "b": 2}) == calculer_empreinte(GENESE, {"b": 2, "a": 1})
