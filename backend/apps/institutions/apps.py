from django.apps import AppConfig


class InstitutionsConfig(AppConfig):
    name = "apps.institutions"
    label = "institutions"
    verbose_name = "Établissements"

    def ready(self):
        from . import policies  # noqa: F401 — enregistrement des règles d'autorisation
