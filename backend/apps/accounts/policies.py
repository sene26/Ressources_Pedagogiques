"""Règles d'autorisation de la gestion des comptes (matrice des rôles §2)."""
from apps.core.authz import regle


@regle("Compte", "gerer")
def admin_etablissement_gere_les_comptes(sujet, ressource, ctx):
    return sujet.a_role("ADMIN_ETAB", ctx["etablissement_id"])
