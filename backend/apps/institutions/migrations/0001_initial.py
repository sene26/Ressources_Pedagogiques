# Migration écrite à la main pendant la conception (Django non disponible dans
# l'environnement de rédaction). La CI vérifie `makemigrations --check`.
import uuid

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Pays",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code_iso", models.CharField(max_length=2, unique=True)),
                ("nom", models.CharField(max_length=100)),
                ("devise", models.CharField(default="XOF", max_length=3)),
                ("langue_defaut", models.CharField(default="fr", max_length=10)),
            ],
            options={"db_table": "pays", "verbose_name_plural": "pays", "ordering": ["nom"]},
        ),
        migrations.CreateModel(
            name="TypeEtablissement",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=30, unique=True)),
                ("libelle", models.CharField(max_length=100)),
                ("ordre_enseignement", models.CharField(choices=[
                    ("PRIMAIRE", "Primaire"), ("MOYEN", "Moyen"), ("SECONDAIRE", "Secondaire"),
                    ("SUPERIEUR", "Supérieur"), ("PRO", "Formation professionnelle"), ("MIXTE", "Mixte"),
                ], max_length=20)),
            ],
            options={
                "db_table": "type_etablissement",
                "ordering": ["libelle"],
                "constraints": [
                    models.CheckConstraint(
                        condition=models.Q(("ordre_enseignement__in", ["PRIMAIRE", "MOYEN", "SECONDAIRE", "SUPERIEUR", "PRO", "MIXTE"])),
                        name="ck_type_etab_ordre",
                    )
                ],
            },
        ),
        migrations.CreateModel(
            name="Region",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=20)),
                ("nom", models.CharField(max_length=100)),
                ("pays", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="regions", to="institutions.pays")),
            ],
            options={
                "db_table": "region",
                "ordering": ["nom"],
                "constraints": [models.UniqueConstraint(fields=("pays", "code"), name="uq_region")],
            },
        ),
        migrations.CreateModel(
            name="Etablissement",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("uuid", models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
                ("cree_le", models.DateTimeField(auto_now_add=True)),
                ("modifie_le", models.DateTimeField(auto_now=True)),
                ("nom", models.CharField(max_length=255)),
                ("sigle", models.CharField(blank=True, default="", max_length=30)),
                ("code_officiel", models.CharField(blank=True, max_length=50, null=True, unique=True)),
                ("logo_objet", models.CharField(blank=True, default="", max_length=255)),
                ("langue_defaut", models.CharField(default="fr", max_length=10)),
                ("fuseau_horaire", models.CharField(default="Africa/Dakar", max_length=50)),
                ("devise", models.CharField(default="XOF", max_length=3)),
                ("theme", models.JSONField(blank=True, null=True)),
                ("actif", models.BooleanField(default=True)),
                ("region", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="institutions.region")),
                ("type_etablissement", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="institutions.typeetablissement")),
            ],
            options={"db_table": "etablissement", "ordering": ["nom"]},
        ),
    ]
