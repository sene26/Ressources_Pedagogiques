from django.apps import AppConfig


class AccountsConfig(AppConfig):
    name = "apps.accounts"
    label = "accounts"
    verbose_name = "Comptes et habilitations"

    def ready(self):
        from . import authentication  # noqa: F401 — extension OpenAPI du schéma JWT
