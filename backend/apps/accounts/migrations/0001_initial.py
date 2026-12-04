# Migration écrite à la main pendant la conception ; la CI vérifie `makemigrations --check`.
import uuid

import django.db.models.deletion
import django.db.models.manager
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models

import apps.accounts.models


class Migration(migrations.Migration):
    initial = True
    dependencies = [
        ("auth", "0012_alter_user_first_name_max_length"),
        ("institutions", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Utilisateur",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("password", models.CharField(max_length=128, verbose_name="password")),
                ("last_login", models.DateTimeField(blank=True, null=True, verbose_name="last login")),
                ("is_superuser", models.BooleanField(default=False, help_text="Designates that this user has all permissions without explicitly assigning them.", verbose_name="superuser status")),
                ("uuid", models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
                ("identifiant", models.CharField(help_text="E-mail ou téléphone normalisé", max_length=254, unique=True)),
                ("email", models.EmailField(blank=True, max_length=254, null=True, unique=True)),
                ("telephone", models.CharField(blank=True, max_length=20, null=True, unique=True)),
                ("nom", models.CharField(max_length=150)),
                ("prenoms", models.CharField(max_length=150)),
                ("date_naissance", models.DateField(blank=True, null=True)),
                ("langue", models.CharField(default="fr", max_length=10)),
                ("totp_actif", models.BooleanField(default=False)),
                ("is_active", models.BooleanField(default=True)),
                ("is_staff", models.BooleanField(default=False, help_text="Accès à l'interface d'administration technique")),
                ("is_platform_admin", models.BooleanField(default=False, help_text="Administrateur plateforme : aucun accès au contenu confidentiel (RP-02)")),
                ("cree_le", models.DateTimeField(default=django.utils.timezone.now)),
                ("groups", models.ManyToManyField(blank=True, help_text="The groups this user belongs to. A user will get all permissions granted to each of their groups.", related_name="user_set", related_query_name="user", to="auth.group", verbose_name="groups")),
                ("user_permissions", models.ManyToManyField(blank=True, help_text="Specific permissions for this user.", related_name="user_set", related_query_name="user", to="auth.permission", verbose_name="user permissions")),
            ],
            options={
                "db_table": "utilisateur",
                "constraints": [
                    models.CheckConstraint(
                        condition=models.Q(("email__isnull", False), ("telephone__isnull", False), _connector="OR"),
                        name="ck_utilisateur_contact",
                    )
                ],
            },
            managers=[("objects", apps.accounts.models.GestionnaireUtilisateurs())],
        ),
        migrations.CreateModel(
            name="PermissionMetier",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=100, unique=True)),
                ("description", models.CharField(max_length=255)),
            ],
            options={"db_table": "permission_metier"},
        ),
        migrations.CreateModel(
            name="Role",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=40, unique=True)),
                ("libelle", models.CharField(max_length=100)),
                ("exige_2fa", models.BooleanField(default=False)),
                ("systeme", models.BooleanField(default=True)),
                ("permissions", models.ManyToManyField(blank=True, db_table="role_permission", to="accounts.permissionmetier")),
            ],
            options={"db_table": "role", "ordering": ["libelle"]},
        ),
        migrations.CreateModel(
            name="AppartenanceEtablissement",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("statut", models.CharField(choices=[("ACTIVE", "Active"), ("SUSPENDUE", "Suspendue"), ("CLOSE", "Close")], default="ACTIVE", max_length=15)),
                ("date_debut", models.DateField(default=django.utils.timezone.localdate)),
                ("date_fin", models.DateField(blank=True, null=True)),
                ("matricule", models.CharField(blank=True, default="", max_length=50)),
                ("etablissement", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="appartenances", to="institutions.etablissement")),
                ("utilisateur", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="appartenances", to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "db_table": "appartenance_etablissement",
                "constraints": [
                    models.UniqueConstraint(fields=("utilisateur", "etablissement"), name="uq_appartenance"),
                    models.CheckConstraint(condition=models.Q(("statut__in", ["ACTIVE", "SUSPENDUE", "CLOSE"])), name="ck_app_statut"),
                    models.CheckConstraint(
                        condition=models.Q(("date_fin__isnull", True), ("date_fin__gte", models.F("date_debut")), _connector="OR"),
                        name="ck_app_dates",
                    ),
                ],
                "indexes": [models.Index(fields=["etablissement", "statut"], name="ix_appartenance_etab")],
            },
        ),
        migrations.CreateModel(
            name="AffectationRole",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("type_perimetre", models.CharField(choices=[
                    ("PLATEFORME", "Plateforme"), ("ETABLISSEMENT", "Etablissement"), ("DEPARTEMENT", "Departement"),
                    ("FILIERE", "Filiere"), ("CLASSE", "Classe"), ("DISCIPLINE", "Discipline"), ("UE", "Ue"), ("EC", "Ec"),
                ], default="ETABLISSEMENT", max_length=15)),
                ("perimetre_id", models.PositiveBigIntegerField(blank=True, null=True)),
                ("date_debut", models.DateField(default=django.utils.timezone.localdate)),
                ("date_fin", models.DateField(blank=True, null=True)),
                ("attribue_par", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("etablissement", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="institutions.etablissement")),
                ("role", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="affectations", to="accounts.role")),
                ("utilisateur", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="affectations_roles", to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "db_table": "affectation_role",
                "constraints": [
                    models.UniqueConstraint(fields=("utilisateur", "role", "etablissement", "type_perimetre", "perimetre_id"), name="uq_affectation_role"),
                    models.CheckConstraint(
                        condition=models.Q(("type_perimetre__in", ["PLATEFORME", "ETABLISSEMENT"]), ("perimetre_id__isnull", False), _connector="OR"),
                        name="ck_ar_perimetre_id",
                    ),
                    models.CheckConstraint(
                        condition=models.Q(("type_perimetre", "PLATEFORME"), ("etablissement__isnull", False), _connector="OR"),
                        name="ck_ar_etablissement",
                    ),
                ],
                "indexes": [models.Index(fields=["etablissement", "role"], name="ix_affrole_etab")],
            },
        ),
        migrations.CreateModel(
            name="Consentement",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("finalite", models.CharField(max_length=60)),
                ("version_texte", models.CharField(max_length=20)),
                ("accorde", models.BooleanField()),
                ("date_decision", models.DateTimeField(default=django.utils.timezone.now)),
                ("preuve_objet", models.CharField(blank=True, default="", max_length=255)),
                ("concerne", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="consentements", to=settings.AUTH_USER_MODEL)),
                ("donne_par", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to=settings.AUTH_USER_MODEL)),
                ("etablissement", models.ForeignKey(editable=False, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="institutions.etablissement")),
            ],
            options={
                "db_table": "consentement",
                "abstract": False,
                "base_manager_name": "all_tenants",
                "default_manager_name": "objects",
                "indexes": [models.Index(fields=["etablissement", "concerne", "finalite"], name="ix_consentement")],
            },
            managers=[
                ("objects", django.db.models.manager.Manager()),
                ("all_tenants", django.db.models.manager.Manager()),
            ],
        ),
        migrations.CreateModel(
            name="JetonRafraichissement",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("empreinte", models.CharField(max_length=64, unique=True)),
                ("famille", models.UUIDField(db_index=True)),
                ("expire_le", models.DateTimeField()),
                ("revoque_le", models.DateTimeField(blank=True, null=True)),
                ("remplace", models.BooleanField(default=False)),
                ("cree_le", models.DateTimeField(auto_now_add=True)),
                ("ip", models.CharField(blank=True, default="", max_length=45)),
                ("utilisateur", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="jetons", to=settings.AUTH_USER_MODEL)),
            ],
            options={"db_table": "jeton_rafraichissement"},
        ),
    ]
