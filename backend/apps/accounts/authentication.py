from drf_spectacular.extensions import OpenApiAuthenticationExtension
from rest_framework import authentication, exceptions

from .jetons import JetonInvalide, lire_acces


class JWTAuthentication(authentication.BaseAuthentication):
    mot_cle = "Bearer"

    def authenticate(self, request):
        entete = authentication.get_authorization_header(request).decode("latin-1")
        if not entete:
            return None
        morceaux = entete.split()
        if len(morceaux) != 2 or morceaux[0] != self.mot_cle:
            raise exceptions.AuthenticationFailed("En-tête Authorization mal formé.")
        try:
            utilisateur = lire_acces(morceaux[1])
        except JetonInvalide as exc:
            raise exceptions.AuthenticationFailed(str(exc)) from exc
        return utilisateur, None

    def authenticate_header(self, request):
        return self.mot_cle


class JWTAuthenticationSchema(OpenApiAuthenticationExtension):
    target_class = "apps.accounts.authentication.JWTAuthentication"
    name = "jwt"

    def get_security_definition(self, auto_schema):
        return {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
