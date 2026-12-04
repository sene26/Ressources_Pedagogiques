from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .forms import UtilisateurChangeForm, UtilisateurCreationForm
from .models import AffectationRole, AppartenanceEtablissement, PermissionMetier, Role, Utilisateur


@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    form = UtilisateurChangeForm
    add_form = UtilisateurCreationForm
    ordering = ["nom"]
    list_display = ["identifiant", "nom", "prenoms", "is_active", "is_platform_admin"]
    search_fields = ["identifiant", "nom", "prenoms", "email", "telephone"]
    list_filter = ["is_active", "is_platform_admin", "is_staff"]
    fieldsets = (
        (None, {"fields": ("identifiant", "password")}),
        ("Identité", {"fields": ("nom", "prenoms", "email", "telephone", "date_naissance", "langue")}),
        ("Droits", {"fields": ("is_active", "is_staff", "is_platform_admin", "is_superuser")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("identifiant", "nom", "prenoms", "password1", "password2")}),
    )
    filter_horizontal = []


admin.site.register(Role)
admin.site.register(PermissionMetier)
admin.site.register(AppartenanceEtablissement)
admin.site.register(AffectationRole)
