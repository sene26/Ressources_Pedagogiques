"""API de gestion des comptes de l'établissement actif (F-02, F-05 partiel, RG-04)."""
from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import serializers, status
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import journaliser
from apps.core.pagination import PaginationStandard
from apps.core.permissions import VueEtablissementMixin, exiger

from . import comptes, deux_facteurs, importation
from .identifiants import est_valide, normaliser_identifiant
from .models import AppartenanceEtablissement, JetonReinitialisation, Role, Utilisateur
from .reinitialisation import envoyer_lien


def _exiger_gestion(request):
    exiger(request, "gerer", None, type_ressource="Compte")


def _compte(request, uuid) -> Utilisateur:
    return get_object_or_404(comptes.comptes_de(request.etablissement), uuid=uuid)


def _serialiser(utilisateur: Utilisateur, etablissement) -> dict:
    appartenance = AppartenanceEtablissement.objects.get(utilisateur=utilisateur, etablissement=etablissement)
    return {
        "uuid": str(utilisateur.uuid), "identifiant": utilisateur.identifiant, "nom": utilisateur.nom,
        "prenoms": utilisateur.prenoms, "email": utilisateur.email, "telephone": utilisateur.telephone,
        "statut": appartenance.statut, "matricule": appartenance.matricule,
        "roles": comptes.roles_dans(utilisateur, etablissement),
        "totp_actif": utilisateur.totp_actif, "compte_active": utilisateur.has_usable_password(),
        "derniere_connexion": utilisateur.last_login,
    }


class CreationCompteSerializer(serializers.Serializer):
    identifiant = serializers.CharField(max_length=254)
    nom = serializers.CharField(max_length=150)
    prenoms = serializers.CharField(max_length=150)
    roles = serializers.ListField(child=serializers.CharField(max_length=40), allow_empty=True, default=list)
    matricule = serializers.CharField(max_length=50, required=False, allow_blank=True, default="")
    date_naissance = serializers.DateField(required=False, allow_null=True, default=None)

    def validate_identifiant(self, valeur):
        valeur = normaliser_identifiant(valeur)
        if not est_valide(valeur):
            raise serializers.ValidationError("Adresse e-mail ou numéro de téléphone attendu.")
        return valeur


class ModificationCompteSerializer(serializers.Serializer):
    statut = serializers.ChoiceField(choices=["ACTIVE", "SUSPENDUE"], required=False)
    matricule = serializers.CharField(max_length=50, required=False, allow_blank=True)


class RolesSerializer(serializers.Serializer):
    roles = serializers.ListField(child=serializers.CharField(max_length=40), allow_empty=True)


class RolesView(APIView):
    """Rôles attribuables par un administrateur d'établissement."""

    @extend_schema(responses=dict)
    def get(self, request):
        return Response([{"code": r.code, "libelle": r.libelle, "exige_2fa": r.exige_2fa}
                         for r in Role.objects.exclude(code__in=comptes.ROLES_RESERVES_PLATEFORME).order_by("libelle")])


class ComptesView(VueEtablissementMixin, APIView):
    @extend_schema(parameters=[OpenApiParameter("q", str), OpenApiParameter("role", str)], responses=dict)
    def get(self, request):
        _exiger_gestion(request)
        qs = comptes.comptes_de(request.etablissement).order_by("nom", "prenoms")
        q = request.query_params.get("q", "").strip()
        if q:
            qs = qs.filter(Q(nom__icontains=q) | Q(prenoms__icontains=q) | Q(identifiant__icontains=q))
        role = request.query_params.get("role")
        if role:
            qs = qs.filter(affectations_roles__role__code=role, affectations_roles__etablissement=request.etablissement)
        pagination = PaginationStandard()
        page = pagination.paginate_queryset(qs.distinct(), request, view=self)
        return pagination.get_paginated_response([_serialiser(u, request.etablissement) for u in page])

    @extend_schema(request=CreationCompteSerializer, responses={201: dict, 200: dict})
    def post(self, request):
        _exiger_gestion(request)
        s = CreationCompteSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        try:
            utilisateur, cree = comptes.creer_ou_rattacher(request.etablissement, s.validated_data,
                                                           acteur=request.user, request=request)
        except comptes.OperationRefusee as exc:
            return Response({"roles": [str(exc)]}, status=status.HTTP_400_BAD_REQUEST)
        return Response(_serialiser(utilisateur, request.etablissement),
                        status=status.HTTP_201_CREATED if cree else status.HTTP_200_OK)


class CompteDetailView(VueEtablissementMixin, APIView):
    @extend_schema(responses=dict)
    def get(self, request, uuid):
        _exiger_gestion(request)
        return Response(_serialiser(_compte(request, uuid), request.etablissement))

    @extend_schema(request=ModificationCompteSerializer, responses=dict)
    def patch(self, request, uuid):
        _exiger_gestion(request)
        utilisateur = _compte(request, uuid)
        s = ModificationCompteSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        if s.validated_data.get("statut") == "SUSPENDUE" and utilisateur.pk == request.user.pk:
            return Response({"statut": ["Vous ne pouvez pas suspendre votre propre compte."]}, status=400)
        with transaction.atomic():
            appartenance = AppartenanceEtablissement.objects.select_for_update().get(
                utilisateur=utilisateur, etablissement=request.etablissement
            )
            avant = {"statut": appartenance.statut, "matricule": appartenance.matricule}
            for champ, valeur in s.validated_data.items():
                setattr(appartenance, champ, valeur)
            appartenance.save()
            journaliser(request, "compte.modifier", utilisateur, etablissement_id=request.etablissement.id,
                        details={"avant": avant, "apres": dict(s.validated_data)})
        return Response(_serialiser(utilisateur, request.etablissement))


class RolesCompteView(VueEtablissementMixin, APIView):
    @extend_schema(request=RolesSerializer, responses=dict)
    def put(self, request, uuid):
        _exiger_gestion(request)
        utilisateur = _compte(request, uuid)
        s = RolesSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        try:
            comptes.definir_roles(request.etablissement, utilisateur, [r.upper() for r in s.validated_data["roles"]],
                                  acteur=request.user, request=request)
        except comptes.OperationRefusee as exc:
            return Response({"roles": [str(exc)]}, status=status.HTTP_400_BAD_REQUEST)
        return Response(_serialiser(utilisateur, request.etablissement))


class ReinitialiserSecondFacteurView(VueEtablissementMixin, APIView):
    """Téléphone perdu : l'utilisateur réactivera la double authentification à sa prochaine connexion."""

    @extend_schema(request=None, responses=dict)
    def post(self, request, uuid):
        _exiger_gestion(request)
        utilisateur = _compte(request, uuid)
        deux_facteurs.reinitialiser(utilisateur)
        journaliser(request, "deux_facteurs.reinitialiser", utilisateur, etablissement_id=request.etablissement.id)
        utilisateur.refresh_from_db()
        return Response(_serialiser(utilisateur, request.etablissement))


class RenvoyerActivationView(VueEtablissementMixin, APIView):
    @extend_schema(request=None, responses=dict)
    def post(self, request, uuid):
        _exiger_gestion(request)
        utilisateur = _compte(request, uuid)
        if utilisateur.has_usable_password():
            return Response({"detail": "Ce compte est déjà activé."}, status=status.HTTP_409_CONFLICT)
        canal = envoyer_lien(utilisateur, JetonReinitialisation.Motif.ACTIVATION)
        journaliser(request, "compte.activation_envoyee", utilisateur, etablissement_id=request.etablissement.id,
                    details={"canal": canal})
        if canal == "aucun":
            return Response({"detail": "Aucun canal d'envoi disponible (pas d'e-mail, passerelle SMS non configurée)."},
                            status=status.HTTP_409_CONFLICT)
        return Response({"detail": f"Lien d'activation envoyé ({canal})."})


class ImportComptesView(VueEtablissementMixin, APIView):
    parser_classes = [MultiPartParser]

    @extend_schema(
        request={"multipart/form-data": {"type": "object", "properties": {
            "fichier": {"type": "string", "format": "binary"}, "simulation": {"type": "boolean"}}}},
        responses=dict,
    )
    def post(self, request):
        _exiger_gestion(request)
        fichier = request.FILES.get("fichier")
        if fichier is None:
            return Response({"fichier": ["Fichier CSV ou Excel attendu."]}, status=400)
        if fichier.size > settings.IMPORT_COMPTES_MAX_OCTETS:
            return Response({"fichier": ["Fichier trop volumineux (5 Mo au maximum)."]}, status=400)
        simulation = str(request.data.get("simulation", "true")).lower() in {"1", "true", "oui"}
        contenu = fichier.read()
        nom = fichier.name.lower()
        try:
            if nom.endswith(".xlsx"):
                brutes = importation.lire_xlsx(contenu)
            elif nom.endswith(".csv"):
                brutes = importation.lire_csv(contenu)
            else:
                return Response({"fichier": ["Extension .csv ou .xlsx attendue."]}, status=400)
            lignes = importation.valider(brutes, set(comptes.roles_attribuables()),
                                         max_lignes=settings.IMPORT_COMPTES_MAX_LIGNES)
        except importation.FichierInvalide as exc:
            return Response({"fichier": [str(exc)]}, status=400)
        return Response(comptes.importer(request.etablissement, lignes, acteur=request.user,
                                         simulation=simulation, request=request))
