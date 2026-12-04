"""Utilisateurs, rôles, appartenances et consentements (CDC §2, PM §5)."""
from __future__ import annotations

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone

from apps.core.models import ModeleUUID, TenantScopedModel

from .identifiants import normaliser_identifiant


class GestionnaireUtilisateurs(BaseUserManager):
    use_in_migrations = True

    def _creer(self, identifiant: str, password: str | None, **champs):
        if not identifiant:
            raise ValueError("Un identifiant (e-mail ou téléphone) est obligatoire.")
        identifiant = normaliser_identifiant(identifiant)
        if "@" in identifiant:
            champs.setdefault("email", identifiant)
        else:
            champs.setdefault("telephone", identifiant)
        utilisateur = self.model(identifiant=identifiant, **champs)
        utilisateur.set_password(password)  # mot de passe None → inutilisable (compte à activer)
        utilisateur.save(using=self._db)
        return utilisateur

    def create_user(self, identifiant, password=None, **champs):
        champs.setdefault("is_staff", False)
        champs.setdefault("is_superuser", False)
        return self._creer(identifiant, password, **champs)

    def create_superuser(self, identifiant, password=None, **champs):
        """Administrateur plateforme technique (accès à l'admin Django)."""
        champs.update(is_staff=True, is_superuser=True, is_platform_admin=True)
        return self._creer(identifiant, password, **champs)


class Utilisateur(ModeleUUID, AbstractBaseUser, PermissionsMixin):
    """Compte unique, rattachable à plusieurs établissements (RG-04)."""

    identifiant = models.CharField(max_length=254, unique=True, help_text="E-mail ou téléphone normalisé")
    email = models.EmailField(max_length=254, unique=True, null=True, blank=True)
    telephone = models.CharField(max_length=20, unique=True, null=True, blank=True)
    nom = models.CharField(max_length=150)
    prenoms = models.CharField(max_length=150)
    date_naissance = models.DateField(null=True, blank=True)
    langue = models.CharField(max_length=10, default="fr")
    totp_actif = models.BooleanField(default=False)
    totp_secret = models.TextField(blank=True, default="", help_text="Secret TOTP chiffré (Fernet)")
    totp_dernier_pas = models.BigIntegerField(null=True, blank=True, help_text="Dernier pas TOTP accepté (anti-rejeu)")
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False, help_text="Accès à l'interface d'administration technique")
    is_platform_admin = models.BooleanField(
        default=False, help_text="Administrateur plateforme : aucun accès au contenu confidentiel (RP-02)"
    )
    cree_le = models.DateTimeField(default=timezone.now)

    objects = GestionnaireUtilisateurs()

    USERNAME_FIELD = "identifiant"
    REQUIRED_FIELDS = ["nom", "prenoms"]

    class Meta:
        db_table = "utilisateur"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(email__isnull=False) | models.Q(telephone__isnull=False),
                name="ck_utilisateur_contact",
            )
        ]

    def __str__(self):
        return f"{self.prenoms} {self.nom}"

    # --- Interface attendue par le moteur d'autorisation (apps.core.authz.Sujet) ---
    @property
    def est_admin_plateforme(self) -> bool:
        return self.is_active and self.is_platform_admin

    def _roles_actifs(self) -> set[tuple[str, int | None]]:
        """Cache par instance (donc par requête) des couples (rôle, établissement)."""
        if not hasattr(self, "_cache_roles"):
            aujourd_hui = timezone.localdate()
            lignes = (
                AffectationRole.objects.filter(utilisateur=self, date_debut__lte=aujourd_hui)
                .filter(models.Q(date_fin__isnull=True) | models.Q(date_fin__gte=aujourd_hui))
                .values_list("role__code", "etablissement_id")
            )
            self._cache_roles = set(lignes)
        return self._cache_roles

    def a_role(self, code_role: str, etablissement_id: int | None = None) -> bool:
        if not self.is_active:
            return False
        if etablissement_id is not None and not self.est_membre(etablissement_id):
            return False
        return (code_role, etablissement_id) in self._roles_actifs()

    def est_membre(self, etablissement_id: int | None) -> bool:
        if etablissement_id is None or not self.is_active:
            return False
        if not hasattr(self, "_cache_membres"):
            self._cache_membres = set(
                AppartenanceEtablissement.objects.filter(utilisateur=self, statut="ACTIVE").values_list(
                    "etablissement_id", flat=True
                )
            )
        return etablissement_id in self._cache_membres

    @property
    def exige_2fa(self) -> bool:
        """RG-40 : double authentification obligatoire pour AP, AE, valideurs et gestionnaires financiers."""
        if self.is_platform_admin:
            return True
        aujourd_hui = timezone.localdate()
        return (
            AffectationRole.objects.filter(utilisateur=self, role__exige_2fa=True, date_debut__lte=aujourd_hui)
            .filter(models.Q(date_fin__isnull=True) | models.Q(date_fin__gte=aujourd_hui))
            .exists()
        )

    def vider_cache_droits(self) -> None:
        for attr in ("_cache_roles", "_cache_membres"):
            self.__dict__.pop(attr, None)


class PermissionMetier(models.Model):
    code = models.CharField(max_length=100, unique=True)
    description = models.CharField(max_length=255)

    class Meta:
        db_table = "permission_metier"

    def __str__(self):
        return self.code


class Role(models.Model):
    """Les neuf profils du CDC §2 (rôles système non supprimables)."""

    code = models.CharField(max_length=40, unique=True)
    libelle = models.CharField(max_length=100)
    exige_2fa = models.BooleanField(default=False)
    systeme = models.BooleanField(default=True)
    permissions = models.ManyToManyField(PermissionMetier, blank=True, db_table="role_permission")

    class Meta:
        db_table = "role"
        ordering = ["libelle"]

    def __str__(self):
        return self.libelle


class AppartenanceEtablissement(models.Model):
    """Rattachement d'un compte à un établissement. Table « utilisateur » (non filtrée par
    le contexte) : elle sert justement à vérifier l'accès à un établissement."""

    class Statut(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        SUSPENDUE = "SUSPENDUE", "Suspendue"
        CLOSE = "CLOSE", "Close"

    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.PROTECT, related_name="appartenances")
    etablissement = models.ForeignKey(
        "institutions.Etablissement", on_delete=models.PROTECT, related_name="appartenances"
    )
    statut = models.CharField(max_length=15, choices=Statut.choices, default=Statut.ACTIVE)
    date_debut = models.DateField(default=timezone.localdate)
    date_fin = models.DateField(null=True, blank=True)
    matricule = models.CharField(max_length=50, blank=True, default="")

    class Meta:
        db_table = "appartenance_etablissement"
        constraints = [
            models.UniqueConstraint(fields=["utilisateur", "etablissement"], name="uq_appartenance"),
            models.CheckConstraint(
                condition=models.Q(statut__in=["ACTIVE", "SUSPENDUE", "CLOSE"]), name="ck_app_statut"
            ),
            models.CheckConstraint(
                condition=models.Q(date_fin__isnull=True) | models.Q(date_fin__gte=models.F("date_debut")),
                name="ck_app_dates",
            ),
        ]
        indexes = [models.Index(fields=["etablissement", "statut"], name="ix_appartenance_etab")]


class AffectationRole(models.Model):
    """RBAC : rôle d'un utilisateur dans un périmètre (RG-01, RG-02)."""

    class Perimetre(models.TextChoices):
        PLATEFORME = "PLATEFORME"
        ETABLISSEMENT = "ETABLISSEMENT"
        DEPARTEMENT = "DEPARTEMENT"
        FILIERE = "FILIERE"
        CLASSE = "CLASSE"
        DISCIPLINE = "DISCIPLINE"
        UE = "UE"
        EC = "EC"

    etablissement = models.ForeignKey(
        "institutions.Etablissement", null=True, blank=True, on_delete=models.PROTECT, related_name="+"
    )
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.PROTECT, related_name="affectations_roles")
    role = models.ForeignKey(Role, on_delete=models.PROTECT, related_name="affectations")
    type_perimetre = models.CharField(max_length=15, choices=Perimetre.choices, default=Perimetre.ETABLISSEMENT)
    perimetre_id = models.PositiveBigIntegerField(null=True, blank=True)
    date_debut = models.DateField(default=timezone.localdate)
    date_fin = models.DateField(null=True, blank=True)
    attribue_par = models.ForeignKey(Utilisateur, null=True, blank=True, on_delete=models.PROTECT, related_name="+")

    class Meta:
        db_table = "affectation_role"
        constraints = [
            models.UniqueConstraint(
                fields=["utilisateur", "role", "etablissement", "type_perimetre", "perimetre_id"],
                name="uq_affectation_role",
            ),
            models.CheckConstraint(
                condition=models.Q(type_perimetre__in=["PLATEFORME", "ETABLISSEMENT"])
                | models.Q(perimetre_id__isnull=False),
                name="ck_ar_perimetre_id",
            ),
            models.CheckConstraint(
                condition=models.Q(type_perimetre="PLATEFORME") | models.Q(etablissement__isnull=False),
                name="ck_ar_etablissement",
            ),
        ]
        indexes = [models.Index(fields=["etablissement", "role"], name="ix_affrole_etab")]


class Consentement(TenantScopedModel):
    """Consentement horodaté, jamais modifié : un retrait crée une nouvelle ligne (RG-41)."""

    concerne = models.ForeignKey(Utilisateur, on_delete=models.PROTECT, related_name="consentements")
    donne_par = models.ForeignKey(Utilisateur, null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    finalite = models.CharField(max_length=60)
    version_texte = models.CharField(max_length=20)
    accorde = models.BooleanField()
    date_decision = models.DateTimeField(default=timezone.now)
    preuve_objet = models.CharField(max_length=255, blank=True, default="")

    class Meta(TenantScopedModel.Meta):
        db_table = "consentement"
        indexes = [models.Index(fields=["etablissement", "concerne", "finalite"], name="ix_consentement")]


class JetonRafraichissement(models.Model):
    """Jeton de rafraîchissement rotatif : seul son haché est stocké. La réutilisation
    d'un jeton déjà remplacé révoque toute sa famille (vol présumé)."""

    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name="jetons")
    empreinte = models.CharField(max_length=64, unique=True)
    famille = models.UUIDField(db_index=True)
    expire_le = models.DateTimeField()
    revoque_le = models.DateTimeField(null=True, blank=True)
    remplace = models.BooleanField(default=False)
    cree_le = models.DateTimeField(auto_now_add=True)
    ip = models.CharField(max_length=45, blank=True, default="")

    class Meta:
        db_table = "jeton_rafraichissement"


class CodeSecours(models.Model):
    """Codes de secours de la double authentification (usage unique, stockés hachés)."""

    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name="codes_secours")
    empreinte = models.CharField(max_length=64)
    utilise_le = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "code_secours"
        constraints = [models.UniqueConstraint(fields=["utilisateur", "empreinte"], name="uq_code_secours")]


class JetonReinitialisation(models.Model):
    """Lien de réinitialisation ou d'activation du mot de passe : usage unique, haché, court."""

    class Motif(models.TextChoices):
        OUBLI = "OUBLI", "Mot de passe oublié"
        ACTIVATION = "ACTIVATION", "Activation du compte"

    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name="jetons_reinitialisation")
    empreinte = models.CharField(max_length=64, unique=True)
    motif = models.CharField(max_length=10, choices=Motif.choices, default=Motif.OUBLI)
    expire_le = models.DateTimeField()
    utilise_le = models.DateTimeField(null=True, blank=True)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "jeton_reinitialisation"
