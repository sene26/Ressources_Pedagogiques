"""Gestion des comptes d'un établissement par son administrateur (F-02, matrice des rôles §2)."""
from __future__ import annotations

from django.db import transaction

from apps.audit.services import journaliser

from . import importation
from .models import AffectationRole, AppartenanceEtablissement, JetonReinitialisation, Role, Utilisateur
from .reinitialisation import envoyer_lien

ROLES_RESERVES_PLATEFORME = {"ADMIN_PLATEFORME"}


class OperationRefusee(Exception):
    pass


def roles_attribuables() -> dict[str, Role]:
    return {r.code: r for r in Role.objects.exclude(code__in=ROLES_RESERVES_PLATEFORME)}


def comptes_de(etablissement):
    return Utilisateur.objects.filter(appartenances__etablissement=etablissement).distinct()


def roles_dans(utilisateur: Utilisateur, etablissement) -> list[str]:
    return sorted(
        AffectationRole.objects.filter(utilisateur=utilisateur, etablissement=etablissement)
        .values_list("role__code", flat=True)
    )


@transaction.atomic
def creer_ou_rattacher(etablissement, donnees: dict, *, acteur, request=None) -> tuple[Utilisateur, bool]:
    """Crée le compte, ou rattache un compte existant (même identifiant) : un compte unique (RG-04).

    Un compte existant n'est jamais modifié (nom, mot de passe) par un autre établissement.
    """
    utilisateur = Utilisateur.objects.filter(identifiant=donnees["identifiant"]).first()
    cree = utilisateur is None
    if cree:
        utilisateur = Utilisateur.objects.create_user(
            donnees["identifiant"], None, nom=donnees["nom"], prenoms=donnees["prenoms"],
            date_naissance=donnees.get("date_naissance"),
        )
    appartenance, _ = AppartenanceEtablissement.objects.get_or_create(
        utilisateur=utilisateur, etablissement=etablissement,
        defaults={"matricule": donnees.get("matricule", "")},
    )
    if appartenance.statut != AppartenanceEtablissement.Statut.ACTIVE:
        appartenance.statut = AppartenanceEtablissement.Statut.ACTIVE
        appartenance.save(update_fields=["statut"])
    ajouter_roles(etablissement, utilisateur, donnees.get("roles", []), acteur=acteur)
    journaliser(request, "compte.creer" if cree else "compte.rattacher", utilisateur,
                etablissement_id=etablissement.id, details={"roles": donnees.get("roles", [])})
    if cree:
        transaction.on_commit(lambda: envoyer_lien(utilisateur, JetonReinitialisation.Motif.ACTIVATION))
    return utilisateur, cree


def ajouter_roles(etablissement, utilisateur, codes, *, acteur) -> None:
    disponibles = roles_attribuables()
    for code in codes:
        if code not in disponibles:
            raise OperationRefusee(f"Rôle non attribuable : {code}")
        AffectationRole.objects.get_or_create(
            utilisateur=utilisateur, role=disponibles[code], etablissement=etablissement,
            type_perimetre=AffectationRole.Perimetre.ETABLISSEMENT, perimetre_id=None,
            defaults={"attribue_par": acteur},
        )


@transaction.atomic
def definir_roles(etablissement, utilisateur, codes: list[str], *, acteur, request=None) -> list[str]:
    codes = sorted(set(codes))
    avant = roles_dans(utilisateur, etablissement)
    if utilisateur.pk == acteur.pk and "ADMIN_ETAB" in avant and "ADMIN_ETAB" not in codes:
        raise OperationRefusee("Vous ne pouvez pas retirer votre propre rôle d'administrateur.")
    ajouter_roles(etablissement, utilisateur, codes, acteur=acteur)
    AffectationRole.objects.filter(
        utilisateur=utilisateur, etablissement=etablissement, type_perimetre=AffectationRole.Perimetre.ETABLISSEMENT,
    ).exclude(role__code__in=codes).delete()
    journaliser(request, "compte.roles", utilisateur, etablissement_id=etablissement.id,
                details={"avant": avant, "apres": codes})
    return codes


def importer(etablissement, lignes: list[importation.LigneImport], *, acteur, simulation: bool, request=None) -> dict:
    """Applique les lignes valides. En simulation, tout est exécuté puis annulé :
    le rapport reflète exactement ce que ferait l'import réel."""
    rapport = {"simulation": simulation, "total": len(lignes), "crees": 0, "rattaches": 0,
               "erreurs": [{"ligne": li.numero, "messages": li.erreurs} for li in lignes if not li.valide]}
    with transaction.atomic():
        for ligne in lignes:
            if not ligne.valide:
                continue
            _, cree = creer_ou_rattacher(etablissement, ligne.donnees, acteur=acteur, request=None)
            rapport["crees" if cree else "rattaches"] += 1
        if simulation:
            transaction.set_rollback(True)
    if not simulation:
        details = {k: rapport[k] for k in ("total", "crees", "rattaches")} | {"erreurs": len(rapport["erreurs"])}
        journaliser(request, "compte.importer", None, etablissement_id=etablissement.id, details=details)
    return rapport
