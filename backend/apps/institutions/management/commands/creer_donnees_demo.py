"""Crée un jeu de données FICTIVES pour le développement et la recette (PM §18).

Refuse de s'exécuter en production. Les mots de passe sont générés aléatoirement
et affichés une seule fois, sauf si DEMO_MOT_DE_PASSE est défini.
"""
import os
import secrets

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts.models import AffectationRole, AppartenanceEtablissement, Role, Utilisateur
from apps.institutions.models import Etablissement, Region, TypeEtablissement

ETABLISSEMENTS = [
    ("DEMO-LYC", "Lycée pilote de démonstration", "LPD", "LYCEE", "TH"),
    ("DEMO-UNI", "Université de démonstration", "UD", "UNIVERSITE", "ZG"),
]

# (identifiant, prénoms, nom, [(code établissement, rôle)], admin plateforme)
COMPTES = [
    ("admin.plateforme@demo.invalid", "Fatou", "Sow", [], True),
    ("admin.lycee@demo.invalid", "Ibrahima", "Fall", [("DEMO-LYC", "ADMIN_ETAB")], False),
    ("admin.universite@demo.invalid", "Mariama", "Ba", [("DEMO-UNI", "ADMIN_ETAB")], False),
    ("enseignante@demo.invalid", "Awa", "Ndiaye", [("DEMO-UNI", "ENSEIGNANT"), ("DEMO-LYC", "ENSEIGNANT")], False),
    ("valideur@demo.invalid", "Cheikh", "Diop", [("DEMO-UNI", "VALIDEUR")], False),
    ("etudiant@demo.invalid", "Moussa", "Sarr", [("DEMO-UNI", "APPRENANT")], False),
]


class Command(BaseCommand):
    help = "Crée des établissements et des comptes fictifs (jamais en production)."

    def handle(self, *args, **options):
        if not settings.DEBUG and os.environ.get("AUTORISER_DONNEES_DEMO") != "1":
            raise CommandError("Données de démonstration refusées hors développement (DEBUG=False).")
        call_command("charger_referentiels")
        mot_de_passe = os.environ.get("DEMO_MOT_DE_PASSE") or secrets.token_urlsafe(12)
        with transaction.atomic():
            etabs = {}
            for code, nom, sigle, type_code, region_code in ETABLISSEMENTS:
                etabs[code], _ = Etablissement.objects.update_or_create(
                    code_officiel=code,
                    defaults={
                        "nom": nom, "sigle": sigle,
                        "type_etablissement": TypeEtablissement.objects.get(code=type_code),
                        "region": Region.objects.get(pays__code_iso="SN", code=region_code),
                    },
                )
            for identifiant, prenoms, nom, roles, admin in COMPTES:
                user = Utilisateur.objects.filter(identifiant=identifiant).first()
                if user is None:
                    user = Utilisateur.objects.create_user(identifiant, mot_de_passe, prenoms=prenoms, nom=nom,
                                                           is_platform_admin=admin)
                for code_etab, code_role in roles:
                    etab = etabs[code_etab]
                    AppartenanceEtablissement.objects.get_or_create(utilisateur=user, etablissement=etab)
                    AffectationRole.objects.get_or_create(
                        utilisateur=user, role=Role.objects.get(code=code_role), etablissement=etab,
                        type_perimetre="ETABLISSEMENT", perimetre_id=None,
                    )
        self.stdout.write(self.style.SUCCESS("Données fictives créées :"))
        for identifiant, *_ in COMPTES:
            self.stdout.write(f"  {identifiant}")
        if not os.environ.get("DEMO_MOT_DE_PASSE"):
            message = f"Mot de passe des nouveaux comptes (affiché une seule fois) : {mot_de_passe}"
            self.stdout.write(self.style.WARNING(message))
