"""Environnement de développement (Docker Compose local)."""
from .base import *  # noqa: F401,F403
from .base import JWT, env_liste

DEBUG = True
ALLOWED_HOSTS = env_liste("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,backend")
JWT["COOKIE_SECURE"] = False  # HTTP en local uniquement
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = "mailpit"
EMAIL_PORT = 1025
