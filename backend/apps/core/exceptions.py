"""Erreurs métier et format d'erreur homogène de l'API."""
from __future__ import annotations

import logging

from django.db import IntegrityError, OperationalError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

from .tenant import ContexteEtablissementAbsent, EtablissementIncoherent

journal = logging.getLogger(__name__)

# Erreurs levées par les déclencheurs MariaDB (SIGNAL SQLSTATE '45000') : code MySQL 1644.
CODE_SIGNAL_MARIADB = 1644


def gestionnaire_exceptions(exc, context):
    reponse = exception_handler(exc, context)
    if reponse is not None:
        return reponse

    if isinstance(exc, (ContexteEtablissementAbsent, EtablissementIncoherent)):
        journal.error("Violation d'isolation entre établissements : %s", exc)
        return Response({"detail": "Requête incohérente avec l'établissement actif."}, status=status.HTTP_403_FORBIDDEN)

    if isinstance(exc, OperationalError) and exc.args and exc.args[0] == CODE_SIGNAL_MARIADB:
        # Règle de gestion garantie par un déclencheur : message métier explicite (PM §21 : ne pas masquer).
        return Response({"detail": str(exc.args[1]) if len(exc.args) > 1 else "Règle de gestion violée."},
                        status=status.HTTP_409_CONFLICT)

    if isinstance(exc, IntegrityError):
        journal.warning("Contrainte d'intégrité : %s", exc)
        return Response({"detail": "Contrainte d'intégrité non respectée.", "code": "integrite"},
                        status=status.HTTP_409_CONFLICT)
    return None
