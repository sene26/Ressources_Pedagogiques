"""Connexion, rafraîchissement, déconnexion, profil courant (F-03, partie sans 2FA)."""
from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.models import update_last_login
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.audit.services import journal_connexion
from apps.core.reseau import adresse_ip

from . import jetons
from .models import normaliser_identifiant
from .serializers import ConnexionSerializer, MoiSerializer


def _ip(request) -> str:
    return adresse_ip(request)


def _poser_cookie(reponse: Response, valeur: str) -> None:
    conf = settings.JWT
    reponse.set_cookie(
        conf["COOKIE_RAFRAICHISSEMENT"], valeur,
        max_age=int(conf["DUREE_RAFRAICHISSEMENT"].total_seconds()),
        httponly=True, secure=conf["COOKIE_SECURE"], samesite="Strict", path="/api/v1/auth/",
    )


class ConnexionView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "connexion"

    @extend_schema(request=ConnexionSerializer, responses={200: dict, 401: dict})
    def post(self, request):
        serializer = ConnexionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        identifiant = normaliser_identifiant(serializer.validated_data["identifiant"])
        utilisateur = authenticate(request, identifiant=identifiant,
                                   password=serializer.validated_data["mot_de_passe"])
        if utilisateur is None:
            journal_connexion(None, succes=False, request=request, identifiant_saisi=identifiant)
            # Message identique quel que soit le motif : pas d'énumération des comptes.
            return Response({"detail": "Identifiant ou mot de passe incorrect."}, status=status.HTTP_401_UNAUTHORIZED)
        journal_connexion(utilisateur, succes=True, request=request)
        update_last_login(None, utilisateur)
        reponse = Response({"acces": jetons.emettre_acces(utilisateur), "utilisateur": MoiSerializer(utilisateur).data})
        _poser_cookie(reponse, jetons.emettre_rafraichissement(utilisateur, ip=_ip(request)))
        return reponse


class RafraichissementView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(request=None, responses={200: dict, 401: dict})
    def post(self, request):
        valeur = request.COOKIES.get(settings.JWT["COOKIE_RAFRAICHISSEMENT"])
        if not valeur:
            return Response({"detail": "Session absente."}, status=status.HTTP_401_UNAUTHORIZED)
        try:
            utilisateur, nouveau = jetons.faire_tourner(valeur, ip=_ip(request))
        except jetons.JetonInvalide as exc:
            reponse = Response({"detail": str(exc)}, status=status.HTTP_401_UNAUTHORIZED)
            reponse.delete_cookie(settings.JWT["COOKIE_RAFRAICHISSEMENT"], path="/api/v1/auth/")
            return reponse
        reponse = Response({"acces": jetons.emettre_acces(utilisateur)})
        _poser_cookie(reponse, nouveau)
        return reponse


class DeconnexionView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(request=None, responses={204: None})
    def post(self, request):
        valeur = request.COOKIES.get(settings.JWT["COOKIE_RAFRAICHISSEMENT"])
        if valeur:
            jetons.revoquer(valeur)
        reponse = Response(status=status.HTTP_204_NO_CONTENT)
        reponse.delete_cookie(settings.JWT["COOKIE_RAFRAICHISSEMENT"], path="/api/v1/auth/")
        return reponse


class MoiView(APIView):
    @extend_schema(responses=MoiSerializer)
    def get(self, request):
        return Response(MoiSerializer(request.user).data)
