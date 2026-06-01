"""AccountsAppConfig — wires signals and discovery."""
from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.accounts"
    label = "accounts"
    verbose_name = "Accounts"

    def ready(self) -> None:
        # Import signal handlers here when you add them in Week 4.
        # from . import signals  # noqa: F401
        return
