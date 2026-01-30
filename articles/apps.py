from django.apps import AppConfig


class ArticlesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "articles"

    def ready(self):
        """Import signals when the app is ready."""
        import articles.signals  # noqa: F401
