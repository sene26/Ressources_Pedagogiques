"""Publication et consommation de l'outbox transactionnelle (architecture §6.2)."""
from __future__ import annotations

import logging
from collections.abc import Callable

from django.db import transaction
from django.utils import timezone

from .models import OutboxEvenement
from .tenant import etablissement_courant

journal = logging.getLogger(__name__)

# type_evenement -> liste de consommateurs ; alimenté par les applications (search, notifications…)
_consommateurs: dict[str, list[Callable[[OutboxEvenement], None]]] = {}


def abonner(type_evenement: str, consommateur: Callable[[OutboxEvenement], None]) -> None:
    _consommateurs.setdefault(type_evenement, []).append(consommateur)


def publier(type_evenement: str, agregat, charge_utile: dict | None = None) -> OutboxEvenement:
    """À appeler DANS la transaction de la modification métier."""
    return OutboxEvenement.objects.create(
        etablissement_id=getattr(agregat, "etablissement_id", None) or etablissement_courant(),
        type_evenement=type_evenement,
        agregat_type=type(agregat).__name__,
        agregat_id=agregat.pk,
        charge_utile=charge_utile or {},
    )


def traiter_lot(taille: int = 100, max_tentatives: int = 10) -> int:
    """Consomme un lot d'événements ; `SKIP LOCKED` permet plusieurs workers en parallèle."""
    traites = 0
    with transaction.atomic():
        lot = list(
            OutboxEvenement.objects.select_for_update(skip_locked=True)
            .filter(traite_le__isnull=True, tentatives__lt=max_tentatives)
            .order_by("id")[:taille]
        )
        for evt in lot:
            try:
                with transaction.atomic():
                    for consommateur in _consommateurs.get(evt.type_evenement, []):
                        consommateur(evt)
                evt.traite_le = timezone.now()
                evt.derniere_erreur = ""
                traites += 1
            except Exception as exc:  # noqa: BLE001 — l'erreur est conservée et l'événement réessayé
                evt.tentatives += 1
                evt.derniere_erreur = repr(exc)[:2000]
                journal.warning("Outbox %s en échec (%s) : %s", evt.pk, evt.type_evenement, exc)
            evt.save(update_fields=["traite_le", "tentatives", "derniere_erreur"])
    return traites
