"""Vérifie l'intégrité de la chaîne du journal d'audit (à planifier quotidiennement)."""
from django.core.management.base import BaseCommand, CommandError

from apps.audit.chaine import verifier_chaine
from apps.audit.models import JournalAudit


class Command(BaseCommand):
    help = "Vérifie le chaînage SHA-256 du journal d'audit."

    def handle(self, *args, **options):
        entrees = (
            (e.empreinte_precedente, e.empreinte, e.champs_chaines())
            for e in JournalAudit.objects.order_by("id").iterator(chunk_size=2000)
        )
        index = verifier_chaine(entrees)
        if index is not None:
            raise CommandError(f"Journal d'audit altéré à partir de l'entrée n° {index + 1} (ordre chronologique).")
        self.stdout.write(self.style.SUCCESS("Journal d'audit intègre."))
