from django.apps import AppConfig


class WcmtpoliticsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'wcmtpolitics'

    def ready(self):
        import wcmtpolitics.signals