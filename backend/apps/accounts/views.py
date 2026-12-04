"""Connexion en une ou deux étapes, double authentification, mot de passe oublié, profil (F-03, RG-40)."""
from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.models import update_last_login
from django.core.exceptions import ValidationError as ErreurValidationDjango
from drf_spectacular.utils import extend_schema
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.audit.services import evenement_securite, journal_connexion, journaliser
from apps.core.reseau import adresse_ip

from . import deux_facteurs, jetons, reinitialisation
from .models import normaliser_identifiant
from .serializers import ConnexionSerializer, MoiSerializer


def _poser_cookie(reponse: Response, valeur: str) -> None:
    conf = settings.JWT
    reponse.set_cookie(
        conf["COOKIE_RAFRAICHISSEMENT"], valeur,
        max_age=int(conf["DUREE_RAFRAICHISSEMENT"].total_seconds()),
        httponly=True, secure=conf["COOKIE_SECURE"], samesite="Strict", path="/api/v1/auth/",
    )


def _ouvrir_session(request, utilisateur, *, methode: str, extra: dict | None = None) -> Response:
    journal_connexion(utilisateur, succes=True, request=request, methode=methode)
    update_last_login(None, utilisateur)
    corps = {
        "etape": "connecte",
        "acces": jetons.emettre_acces(utilisateur),
        "utilisateur": MoiSerializer(utilisateur).data,
    }
    corps.update(extra or {})
    reponse = Response(corps)
    _poser_cookie(reponse, jetons.emettre_rafraichissement(utilisateur, ip=adresse_ip(request)))
    return reponse


class _SansAuthentification(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []


class ConnexionView(_SansAuthentification):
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
        if utilisateur.exige_2fa:
            # RG-40 : aucun jeton d'accès sans second facteur pour ces profils.
            return Response({
                "etape": "second_facteur" if utilisateur.totp_actif else "activation_second_facteur",
                "jeton_intermediaire": jetons.emettre_intermediaire(utilisateur),
            })
        return _ouvrir_session(request, utilisateur, methode="MDP")


class JetonIntermediaireSerializer(serializers.Serializer):
    jeton_intermediaire = serializers.CharField()


class CodeSerializer(JetonIntermediaireSerializer):
    code = serializers.CharField(max_length=20)


def _utilisateur_intermediaire(request, donnees) -> tuple:
    try:
        return jetons.lire_intermediaire(donnees["jeton_intermediaire"]), None
    except jetons.JetonInvalide as exc:
        return None, Response({"detail": str(exc)}, status=status.HTTP_401_UNAUTHORIZED)


class SecondFacteurView(_SansAuthentification):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "second_facteur"

    @extend_schema(request=CodeSerializer, responses={200: dict, 401: dict})
    def post(self, request):
        s = CodeSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        utilisateur, erreur = _utilisateur_intermediaire(request, s.validated_data)
        if erreur:
            return erreur
        methode = deux_facteurs.verifier(utilisateur, s.validated_data["code"])
        if methode is None:
            journal_connexion(utilisateur, succes=False, request=request, methode="2FA")
            return Response({"detail": "Code incorrect."}, status=status.HTTP_401_UNAUTHORIZED)
        if methode == "secours":
            evenement_securite("AUTRE", "ALERTE", utilisateur=utilisateur,
                               details={"evenement": "code_secours_utilise"})
        return _ouvrir_session(request, utilisateur, methode="2FA")


class ActivationSecondFacteurView(_SansAuthentification):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "second_facteur"

    @extend_schema(request=JetonIntermediaireSerializer, responses={200: dict})
    def post(self, request):
        s = JetonIntermediaireSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        utilisateur, erreur = _utilisateur_intermediaire(request, s.validated_data)
        if erreur:
            return erreur
        try:
            return Response(deux_facteurs.demarrer_activation(utilisateur))
        except deux_facteurs.DeuxFacteursErreur as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_409_CONFLICT)


class ConfirmationSecondFacteurView(_SansAuthentification):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "second_facteur"

    @extend_schema(request=CodeSerializer, responses={200: dict, 400: dict})
    def post(self, request):
        s = CodeSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        utilisateur, erreur = _utilisateur_intermediaire(request, s.validated_data)
        if erreur:
            return erreur
        try:
            codes = deux_facteurs.confirmer_activation(utilisateur, s.validated_data["code"])
        except deux_facteurs.DeuxFacteursErreur as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        journaliser(request, "deux_facteurs.activer", utilisateur, acteur_id=utilisateur.pk)
        utilisateur.refresh_from_db()
        # Les codes de secours ne sont montrés qu'une seule fois.
        return _ouvrir_session(request, utilisateur, methode="2FA", extra={"codes_secours": codes})


class RafraichissementView(_SansAuthentification):
    @extend_schema(request=None, responses={200: dict, 401: dict})
    def post(self, request):
        valeur = request.COOKIES.get(settings.JWT["COOKIE_RAFRAICHISSEMENT"])
        if not valeur:
            return Response({"detail": "Session absente."}, status=status.HTTP_401_UNAUTHORIZED)
        try:
            utilisateur, nouveau = jetons.faire_tourner(valeur, ip=adresse_ip(request))
        except jetons.JetonInvalide as exc:
            reponse = Response({"detail": str(exc)}, status=status.HTTP_401_UNAUTHORIZED)
            reponse.delete_cookie(settings.JWT["COOKIE_RAFRAICHISSEMENT"], path="/api/v1/auth/")
            return reponse
        reponse = Response({"acces": jetons.emettre_acces(utilisateur)})
        _poser_cookie(reponse, nouveau)
        return reponse


class DeconnexionView(_SansAuthentification):
    @extend_schema(request=None, responses={204: None})
    def post(self, request):
        valeur = request.COOKIES.get(settings.JWT["COOKIE_RAFRAICHISSEMENT"])
        if valeur:
            jetons.revoquer(valeur)
        reponse = Response(status=status.HTTP_204_NO_CONTENT)
        reponse.delete_cookie(settings.JWT["COOKIE_RAFRAICHISSEMENT"], path="/api/v1/auth/")
        return reponse


class OubliSerializer(serializers.Serializer):
    identifiant = serializers.CharField(max_length=254)


class ReinitialisationSerializer(serializers.Serializer):
    jeton = serializers.CharField(max_length=200)
    mot_de_passe = serializers.CharField(max_length=256, trim_whitespace=False)


class MotDePasseOubliView(_SansAuthentification):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "oubli"

    @extend_schema(request=OubliSerializer, responses={202: dict})
    def post(self, request):
        s = OubliSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        reinitialisation.demander(s.validated_data["identifiant"])
        return Response(
            {"detail": "Si un compte correspond, un lien de réinitialisation vient d'être envoyé."},
            status=status.HTTP_202_ACCEPTED,
        )


class ReinitialisationView(_SansAuthentification):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "oubli"

    @extend_schema(request=ReinitialisationSerializer, responses={200: dict, 400: dict})
    def post(self, request):
        s = ReinitialisationSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        try:
            utilisateur = reinitialisation.appliquer(s.validated_data["jeton"], s.validated_data["mot_de_passe"])
        except reinitialisation.LienInvalide as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except ErreurValidationDjango as exc:
            return Response({"mot_de_passe": list(exc.messages)}, status=status.HTTP_400_BAD_REQUEST)
        journaliser(request, "mot_de_passe.reinitialiser", utilisateur, acteur_id=utilisateur.pk)
        return Response({"detail": "Mot de passe enregistré. Vous pouvez vous connecter."})


class MoiView(APIView):
    @extend_schema(responses=MoiSerializer)
    def get(self, request):
        return Response(MoiSerializer(request.user).data)
