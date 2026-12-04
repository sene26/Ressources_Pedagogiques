# Migration écrite à la main ; la CI vérifie `makemigrations --check`.
import django.db.models.deletion
import django.db.models.manager
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("institutions", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ParametreInstitutionnel",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("cle", models.CharField(max_length=100)),
                ("valeur", models.JSONField()),
                ("modifie_le", models.DateTimeField(auto_now=True)),
                ("etablissement", models.ForeignKey(editable=False, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="institutions.etablissement")),
                ("modifie_par", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "db_table": "parametre_institutionnel",
                "abstract": False,
                "base_manager_name": "all_tenants",
                "default_manager_name": "objects",
                "constraints": [models.UniqueConstraint(fields=("etablissement", "cle"), name="uq_parametre")],
            },
            managers=[
                ("objects", django.db.models.manager.Manager()),
                ("all_tenants", django.db.models.manager.Manager()),
            ],
        ),
    ]
