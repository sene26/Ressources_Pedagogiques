"""Moteur d'autorisation — logique pure, avec des sujets et ressources simulés."""
from dataclasses import dataclass, field

import pytest

from apps.core import tenant
from apps.core.authz import Registre


@dataclass
class Sujet:
    id: int
    roles: set = field(default_factory=set)  # {(code, etablissement_id)}
    admin_plateforme: bool = False
    is_authenticated: bool = True

    def a_role(self, code, etablissement_id=None):
        return (code, etablissement_id) in self.roles

    @property
    def est_admin_plateforme(self):
        return self.admin_plateforme


@dataclass
class Document:
    etablissement_id: int
    auteurs: tuple = ()
    est_confidentiel: bool = False
    TYPE_RESSOURCE = "Document"


@pytest.fixture
def registre():
    r = Registre()

    @r.regle("Document", "lire")
    def admin_etab(sujet, doc, ctx):
        return sujet.a_role("ADMIN_ETAB", doc.etablissement_id)

    @r.regle("Document", "lire")
    def admin_plateforme(sujet, doc, ctx):
        return sujet.est_admin_plateforme

    @r.regle("Document", "lire", nominative=True)
    def auteur(sujet, doc, ctx):
        return sujet.id in doc.auteurs

    return r


def test_refus_par_defaut_sans_regle(registre):
    assert not registre.verifier(Sujet(1), "supprimer", Document(1))


def test_non_authentifie_refuse(registre):
    assert not registre.verifier(Sujet(1, is_authenticated=False), "lire", Document(1, auteurs=(1,)))
    assert not registre.verifier(None, "lire", Document(1))


def test_admin_etablissement_lit_un_document_interne(registre):
    sujet = Sujet(1, roles={("ADMIN_ETAB", 7)})
    with tenant.contexte_etablissement(7):
        assert registre.verifier(sujet, "lire", Document(7))


def test_ressource_d_un_autre_etablissement_refusee(registre):
    sujet = Sujet(1, roles={("ADMIN_ETAB", 8)}, admin_plateforme=True)
    with tenant.contexte_etablissement(7):
        decision = registre.verifier(sujet, "lire", Document(8, auteurs=(1,)))
    assert not decision
    assert "autre établissement" in decision.motif


def test_rp02_admin_plateforme_sans_acces_au_confidentiel(registre):
    """RP-02 : ni l'administrateur plateforme ni l'AE n'accèdent à un sujet confidentiel."""
    sujet = Sujet(1, roles={("ADMIN_ETAB", 7)}, admin_plateforme=True)
    with tenant.contexte_etablissement(7):
        decision = registre.verifier(sujet, "lire", Document(7, auteurs=(2,), est_confidentiel=True))
    assert not decision
    assert decision.confidentiel


def test_auteur_designe_accede_au_confidentiel(registre):
    with tenant.contexte_etablissement(7):
        assert registre.verifier(Sujet(2), "lire", Document(7, auteurs=(2,), est_confidentiel=True))


def test_confidentiel_sans_regle_nominative_refuse():
    r = Registre()

    @r.regle("Document", "telecharger")
    def tout_le_monde(sujet, doc, ctx):
        return True

    with tenant.contexte_etablissement(1):
        decision = r.verifier(Sujet(1), "telecharger", Document(1, est_confidentiel=True))
    assert not decision and decision.confidentiel
