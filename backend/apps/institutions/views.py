from django.db import transaction
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import journaliser
from apps.core.permissions import VueEtablissementMixin, exiger

from . import parametres
from .models import Etablissement, ParametreInstitutionnel, Pays, Region, TypeEtablissement
from .serializers import (
    EtablissementSerializer,
    ParametreSerializer,
    PaysSerializer,
    RegionSerializer,
    TypeEtablissementSerializer,
)


class PaysViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Pays.objects.all()
    serializer_class = PaysSerializer
    pagination_class = None


class RegionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RegionSerializer
    pagination_class = None

    def get_queryset(self):
        qs = Region.objects.select_related("pays")
        pays = self.request.query_params.get("pays")
        return qs.filter(pays__code_iso=pays.upper()) if pays else qs


class TypeEtablissementViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TypeEtablissement.objects.all()
    serializer_class = TypeEtablissementSerializer
    pagination_class = None


class EtablissementViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.CreateModelMixin,
                           mixins.UpdateModelMixin, viewsets.GenericViewSet):
    """Établissements. Liste : tous pour l'administrateur plateforme, sinon ceux de l'utilisateur."""

    serializer_class = EtablissementSerializer
    lookup_field = "uuid"

    def get_queryset(self):
        qs = Etablissement.objects.select_related("type_etablissement", "region")
        if self.request.user.est_admin_plateforme:
            return qs
        return qs.filter(
            appartenances__utilisateur=self.request.user, appartenances__statut="ACTIVE"
        ).distinct()

    def get_object(self):
        etab = super().get_object()
        exiger(self.request, "lire", etab)
        return etab

    def perform_create(self, serializer):
        exiger(self.request, "creer", Etablissement(), type_ressource="Etablissement")
        with transaction.atomic():
            etab = serializer.save()
            journaliser(self.request, "etablissement.creer", etab, etablissement_id=etab.id)

    def perform_update(self, serializer):
        exiger(self.request, "modifier", serializer.instance)
        with transaction.atomic():
            etab = serializer.save()
            journaliser(self.request, "etablissement.modifier", etab, etablissement_id=etab.id,
                        details={"champs": sorted(serializer.validated_data)})


class ParametresView(VueEtablissementMixin, APIView):
    """Paramètres de l'établissement actif (en-tête X-Etablissement)."""

    @extend_schema(responses=ParametreSerializer(many=True))
    def get(self, request):
        exiger(request, "lire", None, type_ressource="ParametreInstitutionnel")
        enregistres = dict(ParametreInstitutionnel.objects.values_list("cle", "valeur"))
        effectifs = parametres.valeurs_effectives(enregistres)
        donnees = [
            {"cle": cle, "libelle": d.libelle, "valeur": effectifs[cle], "defaut": d.defaut,
             "personnalise": cle in enregistres}
            for cle, d in parametres.CATALOGUE.items()
        ]
        return Response(donnees)


class ParametreDetailView(VueEtablissementMixin, APIView):
    @extend_schema(request=ParametreSerializer, responses=ParametreSerializer)
    def put(self, request, cle):
        if cle not in parametres.CATALOGUE:
            return Response({"detail": "Paramètre inconnu."}, status=status.HTTP_404_NOT_FOUND)
        exiger(request, "modifier", None, type_ressource="ParametreInstitutionnel")
        serializer = ParametreSerializer(data=request.data, context={"cle": cle})
        serializer.is_valid(raise_exception=True)
        valeur = serializer.validated_data["valeur"]
        with transaction.atomic():
            param, cree = ParametreInstitutionnel.objects.select_for_update().get_or_create(
                cle=cle, defaults={"valeur": valeur, "modifie_par": request.user}
            )
            ancienne = None if cree else param.valeur
            param.valeur = valeur
            param.modifie_par = request.user
            param.save()
            journaliser(request, "parametre.modifier", param, details={"cle": cle, "avant": ancienne, "apres": valeur})
        d = parametres.CATALOGUE[cle]
        return Response({"cle": cle, "libelle": d.libelle, "valeur": valeur, "defaut": d.defaut, "personnalise": True})
