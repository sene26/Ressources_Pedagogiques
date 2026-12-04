from django.db import connection
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class SanteView(APIView):
    """Contrôle de disponibilité utilisé par Docker et la supervision."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(responses={200: dict, 503: dict})
    def get(self, request):
        etat = {"api": "ok"}
        try:
            with connection.cursor() as curseur:
                curseur.execute("SELECT VERSION()")
                version = curseur.fetchone()[0]
            etat["base"] = "ok"
            etat["mariadb"] = "MariaDB" in version
        except Exception:  # noqa: BLE001 — on rapporte l'indisponibilité, sans détail interne
            etat["base"] = "indisponible"
            return Response(etat, status=503)
        return Response(etat)
