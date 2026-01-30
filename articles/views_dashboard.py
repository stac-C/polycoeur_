from datetime import timedelta

from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, DurationField, ExpressionWrapper, F, Sum
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone

from .models import Article, Submission


@login_required
def user_dashboard(request):
    """Page dashboard pour utilisateur simple."""
    total_submissions = Submission.objects.filter(user=request.user).count()
    approved = Submission.objects.filter(user=request.user, status=Submission.STATUS_APPROVED).count()
    rejected = Submission.objects.filter(user=request.user, status=Submission.STATUS_REJECTED).count()
    pending = Submission.objects.filter(user=request.user, status=Submission.STATUS_PENDING).count()

    return render(request, 'articles/user_dashboard.html', {
        'total_submissions': total_submissions,
        'approved': approved,
        'rejected': rejected,
        'pending': pending,
    })


@login_required
def user_dashboard_data(request):
    """Endpoint JSON: submissions de l'utilisateur par jour + stats complètes."""
    try:
        days = int(request.GET.get('days', 30))
    except (ValueError, TypeError):
        days = 30
    days = max(7, min(days, 180))

    end = timezone.now().date()
    start = end - timedelta(days=days - 1)

    dates = []
    counts = []
    for i in range(days):
        day = start + timedelta(days=i)
        dates.append(day.strftime('%Y-%m-%d'))
        cnt = Submission.objects.filter(user=request.user, created_at__date=day).count()
        counts.append(cnt)

    choice_map = dict(Submission.STATUS_CHOICES)
    status_counts_qs = Submission.objects.filter(user=request.user).values('status').annotate(count=Count('pk'))
    status_map = {choice_map.get(item['status'], item['status']): item['count'] for item in status_counts_qs}
from datetime import timedelta

from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, DurationField, ExpressionWrapper, F, Sum
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone

from .models import Article, Submission


@login_required
def user_dashboard(request):
    """Page dashboard pour utilisateur simple."""
    total_submissions = Submission.objects.filter(user=request.user).count()
    approved = Submission.objects.filter(user=request.user, status=Submission.STATUS_APPROVED).count()
    rejected = Submission.objects.filter(user=request.user, status=Submission.STATUS_REJECTED).count()
    pending = Submission.objects.filter(user=request.user, status=Submission.STATUS_PENDING).count()

    return render(request, 'articles/user_dashboard.html', {
        'total_submissions': total_submissions,
        'approved': approved,
        'rejected': rejected,
        'pending': pending,
    })


@login_required
def user_dashboard_data(request):
    """Endpoint JSON: submissions de l'utilisateur par jour + stats complètes."""
    try:
        days = int(request.GET.get('days', 30))
    except (ValueError, TypeError):
        days = 30
    days = max(7, min(days, 180))

    end = timezone.now().date()
    start = end - timedelta(days=days - 1)

    dates = []
    counts = []
    for i in range(days):
        day = start + timedelta(days=i)
        dates.append(day.strftime('%Y-%m-%d'))
        cnt = Submission.objects.filter(user=request.user, created_at__date=day).count()
        counts.append(cnt)

    choice_map = dict(Submission.STATUS_CHOICES)
    status_counts_qs = Submission.objects.filter(user=request.user).values('status').annotate(count=Count('pk'))
    status_map = {choice_map.get(item['status'], item['status']): item['count'] for item in status_counts_qs}

    total = sum(counts) if counts else 0
    average = total / len(counts) if counts and total > 0 else 0
    max_submissions = max(counts) if counts else 0
    min_submissions = min(counts) if counts else 0

    mid = len(counts) // 2
    first_half = sum(counts[:mid]) if mid > 0 else 0
    second_half = sum(counts[mid:]) if mid < len(counts) else 0
    trend = 'up' if second_half > first_half else ('down' if second_half < first_half else 'stable')

    # Top categories for this user's submissions
    top_cats_qs = Submission.objects.filter(user=request.user, category__isnull=False).values('category__name').annotate(count=Count('id')).order_by('-count')[:5]
    top_categories = [{'name': c['category__name'] or 'Autre', 'count': c['count']} for c in top_cats_qs]

    # Approval times (avg delta per day)
    approval_dates = []
    approval_values = []
    for i in range(days):
        day = start + timedelta(days=i)
        approval_dates.append(day.strftime('%Y-%m-%d'))
        reviewed = Submission.objects.filter(user=request.user, reviewed_at__date=day, status=Submission.STATUS_APPROVED).annotate(delta=ExpressionWrapper(F('reviewed_at') - F('created_at'), output_field=DurationField())).aggregate(avg=Avg('delta'))
        avg = reviewed.get('avg')
        if avg is None:
            approval_values.append(None)
        else:
            approval_values.append(round(avg.total_seconds() / 86400, 2))

    user_total = Submission.objects.filter(user=request.user).count()
    user_approved = Submission.objects.filter(user=request.user, status=Submission.STATUS_APPROVED).count()
    approval_rate = round((user_approved / user_total) * 100, 2) if user_total > 0 else 0

    approved_articles = []
    for s in Submission.objects.filter(user=request.user, status=Submission.STATUS_APPROVED).select_related('category').order_by('-created_at')[:10]:
        approved_articles.append({
            'title': s.title if hasattr(s, 'title') else getattr(s, 'article_title', ''),
            'category': s.category.name if s.category else 'Autre',
            'date': s.created_at.strftime('%d/%m/%Y') if s.created_at else '',
        })

    recent = Submission.objects.filter(user=request.user).order_by('-created_at')[:20]
    recent_activities = []
    for e in recent:
        action = 'soumis' if e.status == Submission.STATUS_PENDING else ('approuvé' if e.status == Submission.STATUS_APPROVED else 'rejeté')
        recent_activities.append({'actor': request.user.get_full_name() or request.user.username, 'action': f"a {action}", 'title': getattr(e, 'title', ''), 'when': e.created_at.strftime('%Y-%m-%d %H:%M') if e.created_at else ''})

    return JsonResponse({
        'dates': dates,
        'counts': counts,
        'status': status_map,
        'total': total,
        'average': round(average, 2),
        'max': max_submissions,
        'min': min_submissions,
        'trend': trend,
        'top_categories': top_categories,
        'approval_times': {'dates': approval_dates, 'values': approval_values},
        'approval_rate': approval_rate,
        'approved_articles': approved_articles,
        'recent_activities': recent_activities,
    })


@staff_member_required
def admin_dashboard(request):
    """Page dashboard pour administrateurs."""
    total_submissions = Submission.objects.count()
    total_articles = Article.objects.count()
    pending = Submission.objects.filter(status=Submission.STATUS_PENDING).count()

    return render(request, 'articles/admin_dashboard.html', {
        'total_submissions': total_submissions,
        'total_articles': total_articles,
        'pending': pending,
    })


@staff_member_required
def admin_dashboard_data(request):
    """Endpoint JSON: stats globales pour l'admin."""
    try:
        days = int(request.GET.get('days', 30))
    except (ValueError, TypeError):
        days = 30
    days = max(7, min(days, 365))

    end = timezone.now().date()
    start = end - timedelta(days=days - 1)

    dates = []
    counts = []
    for i in range(days):
        day = start + timedelta(days=i)
        dates.append(day.strftime('%Y-%m-%d'))
        cnt = Submission.objects.filter(created_at__date=day).count()
        counts.append(cnt)

    active_users = Submission.objects.filter(created_at__date__gte=start).values('user').distinct().count()

    top_cats_qs = Submission.objects.filter(category__isnull=False).values('category__name').annotate(count=Count('id')).order_by('-count')[:5]
    top_categories = [{'name': c['category__name'] or 'Autre', 'count': c['count']} for c in top_cats_qs]

    total_likes = Article.objects.aggregate(total=Sum('likes_count_denorm'))['total'] or 0
    top_liked_articles = []
    for a in Article.objects.order_by('-likes_count_denorm')[:10]:
        top_liked_articles.append({'title': a.title, 'likes': a.likes_count_denorm, 'category': a.category.name if a.category else 'Autre', 'date': a.created_at.strftime('%d/%m/%Y') if a.created_at else ''})

    top_users = []
    for u in Submission.objects.values('user_id', 'user__username').annotate(submissions=Count('id')).order_by('-submissions')[:10]:
        top_users.append({'user_id': u['user_id'], 'username': u['user__username'], 'submissions': u['submissions'], 'approved': Submission.objects.filter(user_id=u['user_id'], status=Submission.STATUS_APPROVED).count()})

    pending_count = Submission.objects.filter(status=Submission.STATUS_PENDING).count()
    articles_this_month = Article.objects.filter(created_at__month=timezone.now().month, created_at__year=timezone.now().year).count()

    total_approved = Submission.objects.filter(status=Submission.STATUS_APPROVED).count()
    total_subs = Submission.objects.count() or 1
    approval_rate = round((total_approved / total_subs) * 100, 2)

    # Recent activities (global)
    recent_qs = Submission.objects.select_related('user').order_by('-created_at')[:50]
    recent_activities = []
    seen = set()
    for e in recent_qs:
        key = (getattr(e, 'status'), getattr(e, 'title', ''), getattr(e, 'created_at', None))
        if key in seen:
            continue
        seen.add(key)
        actor = getattr(e.user, 'get_full_name', None) and e.user.get_full_name() or e.user.username
        action = 'a soumis' if e.status == Submission.STATUS_PENDING else ('a été approuvé' if e.status == Submission.STATUS_APPROVED else 'a été rejeté')
        recent_activities.append({'actor': actor, 'action': action, 'title': getattr(e, 'title', ''), 'when': e.created_at.strftime('%Y-%m-%d %H:%M') if e.created_at else ''})
        if len(recent_activities) >= 20:
            break

    return JsonResponse({
        'dates': dates,
        'counts': counts,
        'active_users': active_users,
        'top_categories': top_categories,
        'total_likes': total_likes,
        'top_liked_articles': top_liked_articles,
        'top_users': top_users,
        'pending_count': pending_count,
        'articles_this_month': articles_this_month,
        'approval_rate': approval_rate,
        'recent_activities': recent_activities,
    })

                recent = Submission.objects.filter(user=request.user).order_by('-created_at')[:20]
                recent_activities = []
                for e in recent:
                    action = 'soumis' if e.status == Submission.STATUS_PENDING else ('approuvé' if e.status == Submission.STATUS_APPROVED else 'rejeté')
                    recent_activities.append({'actor': request.user.get_full_name() or request.user.username, 'action': f"a {action}", 'title': getattr(e, 'title', ''), 'when': e.created_at.strftime('%Y-%m-%d %H:%M') if e.created_at else ''})

                return JsonResponse({
                    'dates': dates,
                    'counts': counts,
                    'status': status_map,
                    'total': total,
                    'average': round(average, 2),
                    'max': max_submissions,
                    'min': min_submissions,
                    'trend': trend,
                    'top_categories': top_categories,
                    'approval_times': {'dates': approval_dates, 'values': approval_values},
                    'approval_rate': approval_rate,
                    'approved_articles': approved_articles,
                    'recent_activities': recent_activities,
                })


            @staff_member_required
            def admin_dashboard(request):
                """Page dashboard pour administrateurs."""
                total_submissions = Submission.objects.count()
                total_articles = Article.objects.count()
                pending = Submission.objects.filter(status=Submission.STATUS_PENDING).count()

                return render(request, 'articles/admin_dashboard.html', {
                    'total_submissions': total_submissions,
                    'total_articles': total_articles,
                    'pending': pending,
                })


            @staff_member_required
            def admin_dashboard_data(request):
                """Endpoint JSON: stats globales pour l'admin."""
                try:
                    days = int(request.GET.get('days', 30))
                except (ValueError, TypeError):
                    days = 30
                days = max(7, min(days, 365))

                end = timezone.now().date()
                start = end - timedelta(days=days - 1)

                dates = []
                counts = []
                for i in range(days):
                    day = start + timedelta(days=i)
                    dates.append(day.strftime('%Y-%m-%d'))
                    cnt = Submission.objects.filter(created_at__date=day).count()
                    counts.append(cnt)

                active_users = Submission.objects.filter(created_at__date__gte=start).values('user').distinct().count()

                top_cats_qs = Submission.objects.filter(category__isnull=False).values('category__name').annotate(count=Count('id')).order_by('-count')[:5]
                top_categories = [{'name': c['category__name'] or 'Autre', 'count': c['count']} for c in top_cats_qs]

                total_likes = Article.objects.aggregate(total=Sum('likes_count_denorm'))['total'] or 0
                top_liked_articles = []
                for a in Article.objects.order_by('-likes_count_denorm')[:10]:
                    top_liked_articles.append({'title': a.title, 'likes': a.likes_count_denorm, 'category': a.category.name if a.category else 'Autre', 'date': a.created_at.strftime('%d/%m/%Y') if a.created_at else ''})

                top_users = []
                for u in Submission.objects.values('user_id', 'user__username').annotate(submissions=Count('id')).order_by('-submissions')[:10]:
                    top_users.append({'user_id': u['user_id'], 'username': u['user__username'], 'submissions': u['submissions'], 'approved': Submission.objects.filter(user_id=u['user_id'], status=Submission.STATUS_APPROVED).count()})

                pending_count = Submission.objects.filter(status=Submission.STATUS_PENDING).count()
                articles_this_month = Article.objects.filter(created_at__month=timezone.now().month, created_at__year=timezone.now().year).count()

                total_approved = Submission.objects.filter(status=Submission.STATUS_APPROVED).count()
                total_subs = Submission.objects.count() or 1
                approval_rate = round((total_approved / total_subs) * 100, 2)

                # Recent activities (global)
                recent_qs = Submission.objects.select_related('user').order_by('-created_at')[:50]
                recent_activities = []
                seen = set()
                for e in recent_qs:
                    key = (getattr(e, 'status'), getattr(e, 'title', ''), getattr(e, 'created_at', None))
                    if key in seen:
                        continue
                    seen.add(key)
                    actor = getattr(e.user, 'get_full_name', None) and e.user.get_full_name() or e.user.username
                    action = 'a soumis' if e.status == Submission.STATUS_PENDING else ('a été approuvé' if e.status == Submission.STATUS_APPROVED else 'a été rejeté')
                    recent_activities.append({'actor': actor, 'action': action, 'title': getattr(e, 'title', ''), 'when': e.created_at.strftime('%Y-%m-%d %H:%M') if e.created_at else ''})
                    if len(recent_activities) >= 20:
                        break

                return JsonResponse({
                    'dates': dates,
                    'counts': counts,
                    'active_users': active_users,
                    'top_categories': top_categories,
                    'total_likes': total_likes,
                    'top_liked_articles': top_liked_articles,
                    'top_users': top_users,
                    'pending_count': pending_count,
                    'articles_this_month': articles_this_month,
                    'approval_rate': approval_rate,
                    'recent_activities': recent_activities,
                })

        approval_times_dates.append(day.strftime('%Y-%m-%d'))    first_half = sum(data[:mid]) if mid > 0 else 0

        reviewed = Submission.objects.filter(reviewed_at__date=day, status=Submission.STATUS_APPROVED).annotate(delta=ExpressionWrapper(F('reviewed_at') - F('created_at'), output_field=DurationField())).aggregate(avg=Avg('delta'))    second_half = sum(data[mid:]) if mid < len(data) else 0

        avg = reviewed.get('avg')    trend = 'up' if second_half > first_half else ('down' if second_half < first_half else 'stable')

        if avg is None:    

            approval_times_values.append(None)    # Utilisateurs actifs (unique users avec submissions)

        else:    active_users = Submission.objects.filter(created_at__date__gte=start).values('user_id').distinct().count()

            approval_times_values.append(round(avg.total_seconds() / 86400, 2))

    # Top categories (articles published within period)

    # Recent activities (mix submissions and reviews), build an event feed    top_cats_qs = Article.objects.filter(created_at__date__gte=start).values('category__name').annotate(count=Count('id')).order_by('-count')[:10]

    recent_subs = list(Submission.objects.order_by('-created_at')[:30].values('id','user_id','title','created_at','status','reviewed_at','reviewer_id'))    top_categories = [{'name': c['category__name'] or 'Autre', 'count': c['count']} for c in top_cats_qs]

    recent_reviews = list(Submission.objects.filter(reviewed_at__isnull=False).order_by('-reviewed_at')[:30].values('id','user_id','title','created_at','status','reviewed_at','reviewer_id'))

    events = []    # Approval times: average days between submission.created_at and submission.reviewed_at for submissions reviewed on each day

    for s in recent_subs:    approval_times_dates = []

        events.append({'ts': s['created_at'].isoformat(), 'type': 'submitted', 'user_id': s['user_id'], 'title': s['title'], 'when': s['created_at'].strftime('%d/%m %H:%M')})    approval_times_values = []

    for r in recent_reviews:    for i in range(days):

        events.append({'ts': r['reviewed_at'].isoformat(), 'type': r['status'], 'user_id': r['user_id'], 'title': r['title'], 'when': r['reviewed_at'].strftime('%d/%m %H:%M')})        day = start + timedelta(days=i)

    events_sorted = sorted(events, key=lambda e: e['ts'], reverse=True)        approval_times_dates.append(day.strftime('%Y-%m-%d'))

    seen = set()        reviewed = Submission.objects.filter(reviewed_at__date=day, status=Submission.STATUS_APPROVED).annotate(delta=ExpressionWrapper(F('reviewed_at') - F('created_at'), output_field=DurationField())).aggregate(avg=Avg('delta'))

    recent_activities = []        avg = reviewed.get('avg')

    User = get_user_model()        if avg is None:

    for e in events_sorted:            approval_times_values.append(None)

        key = (e.get('type'), e.get('title'), e.get('when'))        else:

        if key in seen:            approval_times_values.append(round(avg.total_seconds() / 86400, 2))

            continue

        seen.add(key)    # Approval rate per day (percent of submissions reviewed that day that were approved)

        try:    approval_rate = []

            user = User.objects.filter(id=e.get('user_id')).first()    for i in range(days):

            actor = user.get_full_name() or user.username if user else 'Utilisateur'        day = start + timedelta(days=i)

        except Exception:        total_reviewed = Submission.objects.filter(reviewed_at__date=day).count()

            actor = 'Utilisateur'        approved_count = Submission.objects.filter(reviewed_at__date=day, status=Submission.STATUS_APPROVED).count()

        action = 'a soumis' if e['type'] == 'submitted' else ('a été approuvé' if e['type'] == Submission.STATUS_APPROVED else 'a été rejeté')        rate = round((approved_count / total_reviewed) * 100, 2) if total_reviewed > 0 else None

        recent_activities.append({'actor': actor, 'action': f"{action} : {e.get('title')}", 'when': e.get('when')})        approval_rate.append(rate)

        if len(recent_activities) >= 20:

            break    # Recent activities (mix submissions and reviews), build an event feed

    recent_subs = list(Submission.objects.order_by('-created_at')[:30].values('id','user_id','title','created_at','status','reviewed_at','reviewer_id'))

    # Top liked articles data    recent_reviews = list(Submission.objects.filter(reviewed_at__isnull=False).order_by('-reviewed_at')[:30].values('id','user_id','title','created_at','status','reviewed_at','reviewer_id'))

    top_liked = []    events = []

    for article in Article.objects.order_by('-likes_count_denorm')[:10]:    for s in recent_subs:

        top_liked.append({        events.append({'ts': s['created_at'].isoformat(), 'type': 'submitted', 'user_id': s['user_id'], 'title': s['title'], 'when': s['created_at'].strftime('%d/%m %H:%M')})

            'title': article.title,    for r in recent_reviews:

            'likes': article.likes_count_denorm,        events.append({'ts': r['reviewed_at'].isoformat(), 'type': r['status'], 'user_id': r['user_id'], 'title': r['title'], 'when': r['reviewed_at'].strftime('%d/%m %H:%M')})

            'category': article.category.name if article.category else 'Autre',    events_sorted = sorted(events, key=lambda e: e['ts'], reverse=True)

            'date': article.created_at.strftime('%d/%m/%Y')    seen = set()

        })    recent_activities = []

    User = get_user_model()

    # Global approval rate    for e in events_sorted:

    total_submissions = Submission.objects.count()        key = (e.get('type'), e.get('title'), e.get('when'))

    total_approved = Submission.objects.filter(status=Submission.STATUS_APPROVED).count()        if key in seen:

    global_approval_rate = round((total_approved / max(total_submissions, 1)) * 100, 2)            continue

        seen.add(key)

    return JsonResponse({        try:

        'dates': dates,            user = User.objects.filter(id=e.get('user_id')).first()

        'counts': data,            actor = user.get_full_name() or user.username if user else 'Utilisateur'

        'status': status_map,        except Exception:

        'total': total,            actor = 'Utilisateur'

        'average': round(average, 2),        action = 'a soumis' if e['type'] == 'submitted' else ('a été approuvé' if e['type'] == Submission.STATUS_APPROVED else 'a été rejeté')

        'max': max_submissions,        recent_activities.append({'actor': actor, 'action': f"{action} : {e.get('title')}", 'when': e.get('when')})

        'min': min_submissions,        if len(recent_activities) >= 20:

        'trend': trend,            break

        'active_users': active_users,

        'top_categories': top_categories,    return JsonResponse({

        'total_likes': Article.objects.aggregate(total=Sum('likes_count_denorm'))['total'] or 0,        'dates': dates,

        'top_liked_articles': top_liked,        'counts': data,

        'approval_times': {'dates': approval_times_dates, 'values': approval_times_values},        'status': status_map,

        'approval_rate': global_approval_rate,        'total': total,

        'recent_activities': recent_activities,        'average': round(average, 2),

        # Additional stats for new sections        'max': max_submissions,

        'top_users': [        'min': min_submissions,

            {        'trend': trend,

                'username': u['user__username'],        'active_users': active_users,

                'submissions': u['submissions'],        'top_categories': top_categories,

                'approved': Submission.objects.filter(user_id=u['user_id'], status=Submission.STATUS_APPROVED).count()        # likes metrics using denormalized field (more efficient)

            }        'total_likes': Article.objects.aggregate(total=Sum('likes_count_denorm'))['total'] or 0,

            for u in Submission.objects.values('user_id', 'user__username').annotate(submissions=Count('id')).order_by('-submissions')[:10]        'top_liked_articles': list(Article.objects.order_by('-likes_count_denorm').values_list('title', 'likes_count_denorm', 'category__name', 'created_at__date').values('title', likes='likes_count_denorm', category='category__name', date='created_at__date')[:10]),

        ],        'approval_times': {'dates': approval_times_dates, 'values': approval_times_values},

        'pending_count': Submission.objects.filter(status=Submission.STATUS_PENDING).count(),        'approval_rate': round((Submission.objects.filter(status=Submission.STATUS_APPROVED).count() / max(Submission.objects.count(), 1)) * 100, 2),

        'articles_this_month': Article.objects.filter(created_at__month=timezone.now().month, created_at__year=timezone.now().year).count(),        'recent_activities': recent_activities,

    })        # Additional stats for new sections

        'top_users': [
            {
                'username': u['user__username'],
                'submissions': u['submissions'],
                'approved': Submission.objects.filter(user_id=u['user_id'], status=Submission.STATUS_APPROVED).count()
            }
            for u in Submission.objects.values('user_id', 'user__username').annotate(submissions=Count('id')).order_by('-submissions')[:10]
        ],
        'pending_count': Submission.objects.filter(status=Submission.STATUS_PENDING).count(),
        'articles_this_month': Article.objects.filter(created_at__month=timezone.now().month, created_at__year=timezone.now().year).count(),
    })
