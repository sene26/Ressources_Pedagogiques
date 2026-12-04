"""Crée les neuf profils du CDC §2 (rôles système)."""
from django.db import migrations

ROLES = [
    ("ADMIN_PLATEFORME", "Administrateur de la plateforme", True),
    ("ADMIN_ETAB", "Administrateur d'établissement", True),
    ("VALIDEUR", "Valideur pédagogique", True),
    ("ENSEIGNANT", "Enseignant auteur", False),
    ("CO_AUTEUR", "Co-auteur", False),
    ("APPRENANT", "Apprenant", False),
    ("PARENT", "Parent ou tuteur", False),
    ("DOCUMENTALISTE", "Documentaliste ou archiviste", False),
    ("GESTIONNAIRE_FINANCIER", "Gestionnaire financier", True),
]


def creer_roles(apps, schema_editor):
    Role = apps.get_model("accounts", "Role")
    for code, libelle, exige_2fa in ROLES:
        Role.objects.update_or_create(code=code, defaults={"libelle": libelle, "exige_2fa": exige_2fa, "systeme": True})


def supprimer_roles(apps, schema_editor):
    apps.get_model("accounts", "Role").objects.filter(code__in=[r[0] for r in ROLES], systeme=True).delete()


class Migration(migrations.Migration):
    dependencies = [("accounts", "0001_initial")]
    operations = [migrations.RunPython(creer_roles, supprimer_roles)]
