from django.apps import AppConfig


class HistoriqueConfig(AppConfig):
    name = "historique"

    def ready(self):
        from . import signals  # noqa: F401
