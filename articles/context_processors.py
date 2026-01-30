from .models import Submission
from .models_notification import Notification
from django.conf import settings

def pending_submissions(request):
    """Expose le nombre de soumissions en attente pour les utilisateurs staff."""
    count = 0
    if request.user.is_authenticated and request.user.is_staff:
        count = Submission.objects.filter(status=Submission.STATUS_PENDING).count()
    return {'pending_submissions_count': count}

def notifications(request):
    """Ajoute le nombre de notifications non lues au contexte global."""
    if request.user.is_authenticated and not request.user.is_staff:
        unread_count = Notification.objects.filter(
            user=request.user,
            read=False
        ).count()
        return {'unread_notifications_count': unread_count}
    return {'unread_notifications_count': 0}

def social_urls(request):
    """Expose les URLs des réseaux sociaux (depuis settings)."""
    return {'SOCIAL_URLS': getattr(settings, 'SOCIAL_URLS', {})}
