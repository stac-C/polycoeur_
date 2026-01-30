from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models_notification import Notification

@login_required
def notification_list(request):
    """Affiche la liste des notifications de l'utilisateur."""
    notifications = request.user.notifications.all()
    return render(request, 'articles/notifications.html', {
        'notifications': notifications
    })

@login_required
def mark_notification_read(request, pk):
    """Marque une notification comme lue."""
    if request.method == 'POST':
        notification = request.user.notifications.filter(pk=pk).first()
        if notification:
            notification.read = True
            notification.save()
            return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'}, status=400)

@login_required
def mark_all_notifications_read(request):
    """Marque toutes les notifications comme lues."""
    if request.method == 'POST':
        request.user.notifications.filter(read=False).update(read=True)
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'}, status=400)


@login_required
def unread_count(request):
    """Retourne le nombre de notifications non lues et les 5 récentes (JSON)."""
    unread = request.user.notifications.filter(read=False).count()
    recent_qs = request.user.notifications.all()[:5]
    recent = []
    for n in recent_qs:
        recent.append({
            'id': n.id,
            'type': n.type,
            'message': n.message,
            'created_at': n.created_at.isoformat(),
            'read': n.read,
            'related_submission_id': n.related_submission_id,
        })
    return JsonResponse({'unread': unread, 'recent': recent})