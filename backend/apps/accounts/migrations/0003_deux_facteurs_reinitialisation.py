# Sprint 2 : double authentification, codes de secours, jetons de réinitialisation.
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("accounts", "0002_roles_systeme")]

    operations = [
        migrations.AddField(
            model_name="utilisateur",
            name="totp_secret",
            field=models.TextField(blank=True, default="", help_text="Secret TOTP chiffré (Fernet)"),
        ),
        migrations.AddField(
            model_name="utilisateur",
            name="totp_dernier_pas",
            field=models.BigIntegerField(blank=True, null=True, help_text="Dernier pas TOTP accepté (anti-rejeu)"),
        ),
        migrations.CreateModel(
            name="CodeSecours",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("empreinte", models.CharField(max_length=64)),
                ("utilise_le", models.DateTimeField(blank=True, null=True)),
                ("utilisateur", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                                                  related_name="codes_secours", to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "db_table": "code_secours",
                "constraints": [models.UniqueConstraint(fields=("utilisateur", "empreinte"), name="uq_code_secours")],
            },
        ),
        migrations.CreateModel(
            name="JetonReinitialisation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("empreinte", models.CharField(max_length=64, unique=True)),
                ("motif", models.CharField(choices=[("OUBLI", "Mot de passe oublié"), ("ACTIVATION", "Activation du compte")],
                                           default="OUBLI", max_length=10)),
                ("expire_le", models.DateTimeField()),
                ("utilise_le", models.DateTimeField(blank=True, null=True)),
                ("cree_le", models.DateTimeField(auto_now_add=True)),
                ("utilisateur", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                                                  related_name="jetons_reinitialisation", to=settings.AUTH_USER_MODEL)),
            ],
            options={"db_table": "jeton_reinitialisation"},
        ),
    ]
