"""Adresse IP du client, y compris derrière le proxy Nginx de production."""
from django.conf import settings


def adresse_ip(request) -> str:
    if request is None:
        return ""
    if getattr(settings, "IP_DEPUIS_PROXY", False):
        # Nginx écrase X-Real-IP avec l'adresse vue : la valeur ne peut pas être forgée par le client.
        ip = request.META.get("HTTP_X_REAL_IP", "")
        if ip:
            return ip[:45]
    return request.META.get("REMOTE_ADDR", "")[:45]
