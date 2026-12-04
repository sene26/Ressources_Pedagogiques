"""Paramètres communs à tous les environnements.

Toute valeur sensible vient de l'environnement : aucun secret dans le code (PM §16).
"""
import os
from datetime import timedelta
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent.parent


def env(nom: str, defaut: str | None = None, *, obligatoire: bool = False) -> str:
    valeur = os.environ.get(nom, defaut)
    if obligatoire and not valeur:
        raise ImproperlyConfigured(f"Variable d'environnement manquante : {nom}")
    return valeur or ""


def env_bool(nom: str, defaut: bool = False) -> bool:
    return env(nom, "1" if defaut else "0").lower() in {"1", "true", "oui", "yes"}


def env_liste(nom: str, defaut: str = "") -> list[str]:
    return [v.strip() for v in env(nom, defaut).split(",") if v.strip()]


SECRET_KEY = env("DJANGO_SECRET_KEY", obligatoire=True)
DEBUG = False
ALLOWED_HOSTS = env_liste("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Tiers
    "rest_framework",
    "drf_spectacular",
    "corsheaders",
    # Applications métier (ordre = ordre des dépendances)
    "apps.core",
    "apps.institutions",
    "apps.accounts",
    "apps.audit",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    # Isole le contexte d'établissement de chaque requête (architecture/05 §3 ①)
    "apps.core.middleware.TenantContextMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ]
        },
    }
]

# --- MariaDB (PM §3.3) -------------------------------------------------------
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",  # backend Django pour MySQL et MariaDB
        "NAME": env("MARIADB_DATABASE", "plateforme_pedagogique"),
        "USER": env("MARIADB_APP_USER", obligatoire=True),
        "PASSWORD": env("MARIADB_APP_PASSWORD", obligatoire=True),
        "HOST": env("MARIADB_HOST", "mariadb"),
        "PORT": env("MARIADB_PORT", "3306"),
        # Pas d'ATOMIC_REQUESTS : les services ouvrent leurs transactions explicitement,
        # et un refus d'accès journalisé n'est jamais annulé par le rollback de la requête.
        "ATOMIC_REQUESTS": False,
        "CONN_MAX_AGE": 60,
        "CONN_HEALTH_CHECKS": True,
        "OPTIONS": {
            "charset": "utf8mb4",
            "isolation_level": "read committed",
            "init_command": "SET sql_mode='STRICT_TRANS_TABLES', time_zone='+00:00'",
        },
        "TEST": {
            "CHARSET": "utf8mb4",
            "COLLATION": "utf8mb4_unicode_520_ci",
        },
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_USER_MODEL = "accounts.Utilisateur"

# Argon2id en premier (CDC §6) ; les autres permettent seulement de lire d'anciens hachages.
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 10}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "fr"
LANGUAGES = [("fr", "Français"), ("en", "English")]
TIME_ZONE = "Africa/Dakar"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# --- API REST ------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "apps.accounts.authentication.JWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_PAGINATION_CLASS": "apps.core.pagination.PaginationStandard",
    "PAGE_SIZE": 25,
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": "60/min", "user": "600/min", "connexion": "10/min", "second_facteur": "10/min", "oubli": "5/min",
    },
    "EXCEPTION_HANDLER": "apps.core.exceptions.gestionnaire_exceptions",
}

SPECTACULAR_SETTINGS = {
    "TITLE": "API — Plateforme de gestion des documents pédagogiques",
    "DESCRIPTION": "API REST versionnée (/api/v1). Toutes les ressources locales exigent l'en-tête X-Etablissement.",
    "VERSION": "1.0.0-sprint1",
    "SERVE_INCLUDE_SCHEMA": False,
    "COMPONENT_SPLIT_REQUEST": True,
}

# --- Jetons (architecture §3) ------------------------------------------------------
JWT = {
    "CLE_SIGNATURE": env("JWT_SIGNING_KEY", obligatoire=True),
    "ALGORITHME": "HS256",
    "DUREE_ACCES": timedelta(minutes=10),
    "DUREE_RAFRAICHISSEMENT": timedelta(hours=8),
    "COOKIE_RAFRAICHISSEMENT": "pp_refresh",
    "COOKIE_SECURE": True,
}

CORS_ALLOWED_ORIGINS = env_liste("CORS_ALLOWED_ORIGINS")
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_HEADERS = ["authorization", "content-type", "x-etablissement", "x-csrftoken", "idempotency-key"]
CSRF_TRUSTED_ORIGINS = env_liste("CSRF_TRUSTED_ORIGINS")

# --- Redis / Celery ------------------------------------------------------------------
REDIS_URL = env("REDIS_URL", "redis://redis:6379/0")
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": REDIS_URL,
        "KEY_PREFIX": "pp",
    }
}
CELERY_BROKER_URL = REDIS_URL
CELERY_RESULT_BACKEND = None
CELERY_TASK_ACKS_LATE = True
CELERY_TASK_ROUTES = {
    "apps.core.tasks.*": {"queue": "index"},
}
CELERY_BEAT_SCHEDULE = {
    "traiter-outbox": {"task": "apps.core.tasks.traiter_outbox", "schedule": 10.0},
}

# --- Sécurité ------------------------------------------------------------------------
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Strict"
CSRF_COOKIE_SAMESITE = "Strict"

# Clé de chiffrement des petits secrets stockés en base (secrets TOTP).
CLE_CHIFFREMENT_SECRETS = env("CLE_CHIFFREMENT_SECRETS", obligatoire=True)
NOM_PLATEFORME = env("NOM_PLATEFORME", "Plateforme pedagogique")
# Adresse du front-end, utilisée dans les liens envoyés par e-mail.
FRONTEND_URL = env("FRONTEND_URL", "http://localhost:5173")
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", "ne-pas-repondre@plateforme.invalid")
# Passerelle SMS (AMB-13) : vide = non configurée, aucun SMS n'est envoyé.
SMS_PASSERELLE = env("SMS_PASSERELLE", "")
# Import de comptes (F-02)
IMPORT_COMPTES_MAX_LIGNES = 5000
IMPORT_COMPTES_MAX_OCTETS = 5 * 1024 * 1024

# Clé maîtresse de chiffrement applicatif (fichiers confidentiels, sprint 8).
CLE_MAITRESSE_CHIFFREMENT = env("CLE_MAITRESSE_CHIFFREMENT", "")

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": env("LOG_LEVEL", "INFO")},
}
