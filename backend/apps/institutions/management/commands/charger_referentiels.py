"""Charge les référentiels nationaux du Sénégal (idempotent).

Les 14 régions administratives et les types d'établissements. Les programmes officiels
(disciplines, chapitres, compétences) seront chargés au sprint 3 avec le module academic.
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.institutions.models import Pays, Region, TypeEtablissement

REGIONS_SENEGAL = [
    ("DK", "Dakar"), ("DB", "Diourbel"), ("FK", "Fatick"), ("KA", "Kaffrine"), ("KL", "Kaolack"),
    ("KE", "Kédougou"), ("KD", "Kolda"), ("LG", "Louga"), ("MT", "Matam"), ("SL", "Saint-Louis"),
    ("SE", "Sédhiou"), ("TC", "Tambacounda"), ("TH", "Thiès"), ("ZG", "Ziguinchor"),
]

TYPES = [
    ("ECOLE_ELEMENTAIRE", "École élémentaire", "PRIMAIRE"),
    ("COLLEGE", "Collège d'enseignement moyen", "MOYEN"),
    ("LYCEE", "Lycée", "SECONDAIRE"),
    ("LYCEE_TECHNIQUE", "Lycée technique", "SECONDAIRE"),
    ("UNIVERSITE", "Université", "SUPERIEUR"),
    ("INSTITUT_SUPERIEUR", "Institut supérieur", "SUPERIEUR"),
    ("CENTRE_FP", "Centre de formation professionnelle", "PRO"),
    ("GROUPE_SCOLAIRE", "Groupe scolaire (plusieurs ordres)", "MIXTE"),
]


class Command(BaseCommand):
    help = "Charge les référentiels nationaux du Sénégal."

    @transaction.atomic
    def handle(self, *args, **options):
        senegal, _ = Pays.objects.update_or_create(
            code_iso="SN", defaults={"nom": "Sénégal", "devise": "XOF", "langue_defaut": "fr"}
        )
        for code, nom in REGIONS_SENEGAL:
            Region.objects.update_or_create(pays=senegal, code=code, defaults={"nom": nom})
        for code, libelle, ordre in TYPES:
            TypeEtablissement.objects.update_or_create(
                code=code, defaults={"libelle": libelle, "ordre_enseignement": ordre}
            )
        self.stdout.write(self.style.SUCCESS(
            f"Référentiels chargés : 1 pays, {len(REGIONS_SENEGAL)} régions, {len(TYPES)} types d'établissement."
        ))
