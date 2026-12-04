"""Journal d'audit en ajout seul : déclencheurs MariaDB (modèle physique, fichier 06).

Remarque : TRUNCATE ne déclenche pas les triggers ; le compte applicatif n'a pas le
privilège DROP nécessaire à TRUNCATE (database/initialization/01-comptes.sh).
"""
from django.db import migrations

GENESE = "0" * 64

CREER = [
    """
    CREATE TRIGGER trg_audit_pas_de_modification
    BEFORE UPDATE ON journal_audit
    FOR EACH ROW
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Journal d''audit : modification interdite'
    """,
    """
    CREATE TRIGGER trg_audit_pas_de_suppression
    BEFORE DELETE ON journal_audit
    FOR EACH ROW
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Journal d''audit : suppression interdite'
    """,
]
SUPPRIMER = [
    "DROP TRIGGER IF EXISTS trg_audit_pas_de_modification",
    "DROP TRIGGER IF EXISTS trg_audit_pas_de_suppression",
]


def initialiser_tete(apps, schema_editor):
    apps.get_model("audit", "TeteChaineAudit").objects.get_or_create(id=1, defaults={"empreinte": GENESE})


class Migration(migrations.Migration):
    dependencies = [("audit", "0001_initial")]

    operations = [
        migrations.RunPython(initialiser_tete, migrations.RunPython.noop),
        migrations.RunSQL(sql=CREER, reverse_sql=SUPPRIMER),
    ]
