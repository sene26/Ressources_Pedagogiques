from django.apps import AppConfig


class AccountsConfig(AppConfig):
    name = "apps.accounts"
    label = "accounts"
    verbose_name = "Comptes et habilitations"

    def ready(self):
        from . import authentication, policies  # noqa: F401 — schéma JWT OpenAPI, règles d'autorisation
