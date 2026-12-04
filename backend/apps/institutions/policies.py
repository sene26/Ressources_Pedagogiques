"""Règles d'autorisation des structures institutionnelles (matrice des rôles §2)."""
from apps.core.authz import regle

ADMIN_ETAB = "ADMIN_ETAB"


@regle("Etablissement", "creer")
def admin_plateforme_cree(sujet, ressource, ctx):
    return sujet.est_admin_plateforme


@regle("Etablissement", "lire")
def admin_plateforme_lit(sujet, ressource, ctx):
    return sujet.est_admin_plateforme


@regle("Etablissement", "lire")
def membre_lit_son_etablissement(sujet, etab, ctx):
    return sujet.est_membre(etab.id)


@regle("Etablissement", "modifier")
def admin_plateforme_modifie(sujet, ressource, ctx):
    return sujet.est_admin_plateforme


@regle("Etablissement", "modifier")
def admin_etablissement_modifie(sujet, etab, ctx):
    return sujet.a_role(ADMIN_ETAB, etab.id)


@regle("ParametreInstitutionnel", "lire")
def membre_lit_parametres(sujet, ressource, ctx):
    return sujet.est_membre(ctx["etablissement_id"])


@regle("ParametreInstitutionnel", "modifier")
def admin_etablissement_modifie_parametres(sujet, ressource, ctx):
    return sujet.a_role(ADMIN_ETAB, ctx["etablissement_id"])
