"""Journal d'audit chaîné et en ajout seul (RG-18)."""
import pytest
from django.core.management import CommandError, call_command
from django.db import DatabaseError, transaction

from apps.audit.models import JournalAudit
from apps.audit.services import journaliser

pytestmark = pytest.mark.django_db


def test_chaine_verifiable(admin_a):
    for i in range(5):
        journaliser(None, "test.action", details={"i": i}, acteur_id=admin_a.id)
    call_command("verifier_journal_audit")  # ne lève pas
    entrees = list(JournalAudit.objects.order_by("id"))
    assert all(e.empreinte_precedente == p.empreinte for p, e in zip(entrees, entrees[1:], strict=False))


def test_modification_interdite_par_la_base():
    entree = journaliser(None, "test.action")
    with pytest.raises(DatabaseError):
        with transaction.atomic():
            JournalAudit.objects.filter(pk=entree.pk).update(action="falsifie")


def test_suppression_interdite_par_la_base():
    entree = journaliser(None, "test.action")
    with pytest.raises(DatabaseError):
        with transaction.atomic():
            JournalAudit.objects.filter(pk=entree.pk).delete()


def test_verification_detecte_une_insertion_frauduleuse():
    journaliser(None, "test.action")
    JournalAudit.objects.create(action="insere.a.la.main", objet_type="", empreinte_precedente="0" * 64,
                                empreinte="f" * 64, cree_le=JournalAudit.objects.get().cree_le)
    with pytest.raises(CommandError):
        call_command("verifier_journal_audit")
