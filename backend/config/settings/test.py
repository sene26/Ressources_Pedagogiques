"""Tests automatisés : toujours sur MariaDB réelle (PM §9), jamais sur SQLite."""
import os

os.environ.setdefault("CLE_CHIFFREMENT_SECRETS", "cle-de-test-fictive")

from .base import *  # noqa: E402,F401,F403
from .base import DATABASES, JWT, REST_FRAMEWORK, env  # noqa: E402

# Le compte de test doit pouvoir créer la base test_* : on utilise le compte migrateur.
DATABASES["default"]["USER"] = env("MARIADB_MIGRATOR_USER", DATABASES["default"]["USER"])
DATABASES["default"]["PASSWORD"] = env("MARIADB_MIGRATOR_PASSWORD", DATABASES["default"]["PASSWORD"])

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]  # rapidité des tests uniquement
CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
CELERY_TASK_ALWAYS_EAGER = True
JWT["COOKIE_SECURE"] = False
REST_FRAMEWORK["DEFAULT_THROTTLE_CLASSES"] = []
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
