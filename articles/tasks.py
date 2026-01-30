from celery import shared_task
from django.core.management import call_command
from django.conf import settings


@shared_task(bind=True)
def recalc_dashboard_counters_task(self, fix=True):
    """Celery wrapper to run the management command that recalculates and persists dashboard metrics.

    Returns a dict with status and optional message.
    """
    try:
        # allow tasks to respect a dry-run setting if present
        call_command('recalc_dashboard_counters', fix=fix)
        return {'status': 'ok'}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}
