# Migration écrite à la main ; la CI vérifie `makemigrations --check`.
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="JournalAudit",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("etablissement_id", models.PositiveBigIntegerField(blank=True, null=True)),
                ("acteur_id", models.PositiveBigIntegerField(blank=True, null=True)),
                ("action", models.CharField(max_length=60)),
                ("objet_type", models.CharField(max_length=40)),
                ("objet_id", models.PositiveBigIntegerField(blank=True, null=True)),
                ("resultat", models.CharField(choices=[("SUCCES", "Succes"), ("REFUS", "Refus"), ("ECHEC", "Echec")], default="SUCCES", max_length=8)),
                ("ip", models.CharField(blank=True, default="", max_length=45)),
                ("agent", models.CharField(blank=True, default="", max_length=255)),
                ("details", models.JSONField(blank=True, null=True)),
                ("empreinte_precedente", models.CharField(max_length=64)),
                ("empreinte", models.CharField(max_length=64)),
                ("cree_le", models.DateTimeField()),
            ],
            options={
                "db_table": "journal_audit",
                "indexes": [
                    models.Index(fields=["etablissement_id", "objet_type", "objet_id", "cree_le"], name="ix_audit_objet"),
                    models.Index(fields=["acteur_id", "cree_le"], name="ix_audit_acteur"),
                ],
            },
        ),
        migrations.CreateModel(
            name="TeteChaineAudit",
            fields=[
                ("id", models.PositiveSmallIntegerField(default=1, primary_key=True, serialize=False)),
                ("empreinte", models.CharField(max_length=64)),
            ],
            options={
                "db_table": "journal_audit_tete",
                "constraints": [models.CheckConstraint(condition=models.Q(("id", 1)), name="ck_tete_unique")],
            },
        ),
        migrations.CreateModel(
            name="JournalConnexion",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("utilisateur_id", models.PositiveBigIntegerField(blank=True, null=True)),
                ("identifiant_saisi_hash", models.CharField(blank=True, default="", max_length=64)),
                ("methode", models.CharField(default="MDP", max_length=5)),
                ("succes", models.BooleanField()),
                ("ip", models.CharField(blank=True, default="", max_length=45)),
                ("agent", models.CharField(blank=True, default="", max_length=255)),
                ("cree_le", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "db_table": "journal_connexion",
                "indexes": [
                    models.Index(fields=["utilisateur_id", "cree_le"], name="ix_jc_user"),
                    models.Index(fields=["ip", "cree_le"], name="ix_jc_ip"),
                ],
            },
        ),
        migrations.CreateModel(
            name="EvenementSecurite",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("etablissement_id", models.PositiveBigIntegerField(blank=True, null=True)),
                ("utilisateur_id", models.PositiveBigIntegerField(blank=True, null=True)),
                ("type_evenement", models.CharField(choices=[
                    ("ACCES_REFUSE", "Acces Refuse"), ("ACCES_CONFIDENTIEL_REFUSE", "Acces Confidentiel Refuse"),
                    ("FORCE_BRUTE", "Force Brute"), ("WEBHOOK_INVALIDE", "Webhook Invalide"),
                    ("FICHIER_INFECTE", "Fichier Infecte"), ("TENANT_INCOHERENT", "Tenant Incoherent"),
                    ("JETON_REUTILISE", "Jeton Reutilise"), ("AUTRE", "Autre"),
                ], max_length=30)),
                ("gravite", models.CharField(choices=[("INFO", "Info"), ("ALERTE", "Alerte"), ("CRITIQUE", "Critique")], max_length=8)),
                ("details", models.JSONField(blank=True, null=True)),
                ("traite", models.BooleanField(default=False)),
                ("cree_le", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "db_table": "evenement_securite",
                "indexes": [models.Index(fields=["etablissement_id", "traite", "gravite", "cree_le"], name="ix_es")],
            },
        ),
        migrations.CreateModel(
            name="HistoriqueModification",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("etablissement_id", models.PositiveBigIntegerField(blank=True, null=True)),
                ("table_nom", models.CharField(max_length=64)),
                ("ligne_id", models.PositiveBigIntegerField()),
                ("acteur_id", models.PositiveBigIntegerField(blank=True, null=True)),
                ("avant", models.JSONField(blank=True, null=True)),
                ("apres", models.JSONField(blank=True, null=True)),
                ("cree_le", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "db_table": "historique_modification",
                "indexes": [models.Index(fields=["table_nom", "ligne_id", "cree_le"], name="ix_hm")],
            },
        ),
    ]
