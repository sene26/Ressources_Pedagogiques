"""Formulaires de l'interface d'administration technique pour le modèle utilisateur personnalisé."""
from django.contrib.auth.forms import BaseUserCreationForm, UserChangeForm

from .models import Utilisateur, normaliser_identifiant


class UtilisateurCreationForm(BaseUserCreationForm):
    class Meta:
        model = Utilisateur
        fields = ("identifiant", "nom", "prenoms")

    def clean_identifiant(self):
        return normaliser_identifiant(self.cleaned_data["identifiant"])

    def save(self, commit=True):
        utilisateur = super().save(commit=False)
        if "@" in utilisateur.identifiant:
            utilisateur.email = utilisateur.identifiant
        else:
            utilisateur.telephone = utilisateur.identifiant
        if commit:
            utilisateur.save()
        return utilisateur


class UtilisateurChangeForm(UserChangeForm):
    class Meta:
        model = Utilisateur
        fields = "__all__"
