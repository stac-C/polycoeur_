from django.db import models
from django.conf import settings
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver

class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('article_approved', 'Article approuvé'),
        ('article_rejected', 'Article rejeté'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    message = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    read = models.BooleanField(default=False)
    related_submission = models.ForeignKey(
        'articles.Submission',
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_type_display()} - {self.user.username} - {self.created_at.strftime('%d/%m/%Y %H:%M')}"


# When a notification is created, try to notify the user's websocket group (if Channels is available)
@receiver(post_save, sender=Notification)
def _notify_via_channels(sender, instance, created, **kwargs):
    if not created:
        return
    try:
        from asgiref.sync import async_to_sync
        from channels.layers import get_channel_layer
        channel_layer = get_channel_layer()
        group_name = f'user_notifications_{instance.user_id}'
        payload = {
            'type': 'notification_event',
            'payload': {
                'type': 'unread_count',
                'unread': Notification.objects.filter(user=instance.user, read=False).count(),
                'recent': [
                    {
                        'id': n.id,
                        'type': n.type,
                        'message': n.message,
                        'created_at': n.created_at.isoformat(),
                        'read': n.read,
                        'related_submission_id': n.related_submission_id,
                    } for n in Notification.objects.filter(user=instance.user)[:5]
                ]
            }
        }
        async_to_sync(channel_layer.group_send)(group_name, payload)
    except Exception:
        # Channels not available or error; ignore so creation still works
        return