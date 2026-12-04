"""Tâches Celery transverses et base des tâches locales à un établissement."""
from celery import Task, shared_task

from . import tenant


class TacheEtablissement(Task):
    """Base des tâches portant sur des données locales (architecture/05 §3 ⑤).

    La tâche reçoit `etablissement_id` en argument nommé ; le contexte est restauré
    avant l'exécution. Les règles d'autorisation doivent être réévaluées dans la tâche.
    """

    abstract = True

    def __call__(self, *args, **kwargs):
        etablissement_id = kwargs.get("etablissement_id")
        if etablissement_id is None:
            raise tenant.ContexteEtablissementAbsent(
                f"La tâche {self.name} exige l'argument nommé etablissement_id."
            )
        with tenant.contexte_etablissement(int(etablissement_id)):
            return super().__call__(*args, **kwargs)


@shared_task(name="apps.core.tasks.traiter_outbox")
def traiter_outbox() -> int:
    from .outbox import traiter_lot

    return traiter_lot()
