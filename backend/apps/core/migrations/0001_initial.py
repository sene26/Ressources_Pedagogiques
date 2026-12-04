# Migration écrite à la main ; la CI vérifie `makemigrations --check`.
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = [("institutions", "0001_initial")]

    operations = [
        migrations.CreateModel(
            name="OutboxEvenement",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("type_evenement", models.CharField(max_length=60)),
                ("agregat_type", models.CharField(max_length=40)),
                ("agregat_id", models.PositiveBigIntegerField()),
                ("charge_utile", models.JSONField(default=dict)),
                ("tentatives", models.PositiveSmallIntegerField(default=0)),
                ("derniere_erreur", models.TextField(blank=True, default="")),
                ("traite_le", models.DateTimeField(blank=True, null=True)),
                ("cree_le", models.DateTimeField(auto_now_add=True)),
                ("etablissement", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="institutions.etablissement")),
            ],
            options={
                "db_table": "outbox_evenement",
                "indexes": [models.Index(fields=["traite_le", "id"], name="ix_outbox_a_traiter")],
            },
        ),
    ]
