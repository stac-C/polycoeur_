from datetime import timedelta
import datetime

from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, DurationField, ExpressionWrapper, F, Sum
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone

from .models import Article, Submission, DashboardMetric
import json
from django.core.management import call_command
from django.http import JsonResponse
from . import tasks


@login_required
def user_dashboard(request):
    """Page dashboard pour utilisateur simple."""
    total_submissions = Submission.objects.filter(user=request.user).count()
    approved = Submission.objects.filter(user=request.user, status=Submission.STATUS_APPROVED).count()
    rejected = Submission.objects.filter(user=request.user, status=Submission.STATUS_REJECTED).count()
    pending = Submission.objects.filter(user=request.user, status=Submission.STATUS_PENDING).count()

    # Prepare per-user monthly counts (last 12 months) to seed charts immediately
    # Try to load persisted per-user metrics first (keyed by user id). Fallback to computing live counts.
    try:
        metric_key = f'user_metrics_{request.user.id}'
        m = DashboardMetric.objects.filter(key=metric_key).first()
        if m and isinstance(m.data, dict) and m.data.get('monthly_articles'):
            # persisted metrics use dict monthly_articles: { 'YYYY-MM': count }
            persisted = m.data.get('monthly_articles')
            if isinstance(persisted, dict):
                # convert to list of [month, count]
                items = sorted(list(persisted.items()), key=lambda x: x[0])
                user_monthly = items
            else:
                user_monthly = m.data.get('monthly_articles') or []
        else:
            now = timezone.now().date()
            months = []
            monthly_counts = []
            for i in range(11, -1, -1):
                # compute year and month for i months ago
                total_month = (now.year * 12 + now.month - 1) - i
                y = total_month // 12
                mth = total_month % 12 + 1
                m_date = datetime.date(y, mth, 1)
                label = m_date.strftime('%Y-%m')
                months.append(label)
                cnt = Submission.objects.filter(user=request.user, created_at__year=m_date.year, created_at__month=m_date.month).count()
                monthly_counts.append(cnt)
            user_monthly = list(zip(months, monthly_counts))
    except Exception:
        user_monthly = []

    # Average approval days for this user (approved submissions)
    try:
        avg_delta = Submission.objects.filter(user=request.user, status=Submission.STATUS_APPROVED).annotate(delta=ExpressionWrapper(F('reviewed_at') - F('created_at'), output_field=DurationField())).aggregate(avg=Avg('delta'))
        avg_val = None
        if avg_delta and avg_delta.get('avg'):
            avg_val = round(avg_delta['avg'].total_seconds() / 86400, 2)
    except Exception:
        avg_val = None

    return render(request, 'articles/user_dashboard.html', {
        'total_submissions': total_submissions,
        'approved': approved,
        'rejected': rejected,
        'pending': pending,
        'user_monthly_json': json.dumps(user_monthly),
        'user_avg_approval_days': avg_val,
    })


@login_required
def user_dashboard_data(request):
    """
    Endpoint JSON: données complètes du dashboard utilisateur.
    - Soumissions par jour (graphique principal)
    - Répartition par statut
    - Top catégories
    - Temps moyen d'attente
    - Activité récente
    - Articles approuvés
    """
    try:
        days = int(request.GET.get('days', 30))
    except (ValueError, TypeError):
        days = 30
    days = max(7, min(days, 180))

    end = timezone.now().date()
    start = end - timedelta(days=days - 1)

    # === 1. SOUMISSIONS PAR JOUR (graphique principal) ===
    dates = []
    counts = []
    for i in range(days):
        day = start + timedelta(days=i)
        dates.append(day.strftime('%Y-%m-%d'))
        cnt = Submission.objects.filter(user=request.user, created_at__date=day).count()
        counts.append(cnt)

    total = sum(counts) if counts else 0
    average = (total / len(counts)) if counts else 0
    
    # Tendance
    mid = len(counts) // 2
    first_half = sum(counts[:mid]) if mid > 0 else 0
    second_half = sum(counts[mid:]) if mid < len(counts) else 0
    trend = 'up' if second_half > first_half else ('down' if second_half < first_half else 'stable')

    # === 2. RÉPARTITION PAR STATUT ===
    choice_map = dict(Submission.STATUS_CHOICES)
    status_counts_qs = Submission.objects.filter(user=request.user).values('status').annotate(count=Count('pk'))
    status_map = {choice_map.get(item['status'], item['status']): item['count'] for item in status_counts_qs}
    
    # Assurer que tous les statuts sont présents
    pending_count = status_map.get('En attente', 0)
    approved_count = status_map.get('Approuvé', 0)
    rejected_count = status_map.get('Rejeté', 0)
    
    # === 3. TAUX DE SUCCÈS & APPROBATION ===
    user_total = Submission.objects.filter(user=request.user).count()
    user_approved = Submission.objects.filter(user=request.user, status=Submission.STATUS_APPROVED).count()
    approval_rate = round((user_approved / user_total) * 100, 2) if user_total > 0 else 0

    # === 4. TOP CATÉGORIES ===
    top_cats_qs = Submission.objects.filter(user=request.user, category__isnull=False).values('category__name').annotate(count=Count('id')).order_by('-count')[:5]
    top_categories = [{'name': c['category__name'] or 'Autre', 'count': c['count']} for c in top_cats_qs]

    # === 5. TEMPS MOYEN D'ATTENTE (APPROVAL TIME) ===
    approval_dates = []
    approval_values = []
    daily_avg_approvals = None
    
    for i in range(days):
        day = start + timedelta(days=i)
        approval_dates.append(day.strftime('%Y-%m-%d'))
        reviewed = Submission.objects.filter(user=request.user, reviewed_at__date=day, status=Submission.STATUS_APPROVED).annotate(delta=ExpressionWrapper(F('reviewed_at') - F('created_at'), output_field=DurationField())).aggregate(avg=Avg('delta'))
        avg = reviewed.get('avg')
        if avg is None:
            approval_values.append(None)
        else:
            approval_values.append(round(avg.total_seconds() / 86400, 2))
    
    # Calcul de la moyenne globale
    approved_delta_all = Submission.objects.filter(user=request.user, status=Submission.STATUS_APPROVED).annotate(delta=ExpressionWrapper(F('reviewed_at') - F('created_at'), output_field=DurationField())).aggregate(avg=Avg('delta'))
    if approved_delta_all and approved_delta_all.get('avg'):
        daily_avg_approvals = round(approved_delta_all['avg'].total_seconds() / 86400, 2)

    # === 6. ARTICLES APPROUVÉS ===
    approved_articles = []
    for s in Submission.objects.filter(user=request.user, status=Submission.STATUS_APPROVED).select_related('category').order_by('-reviewed_at')[:10]:
        approved_articles.append({
            'title': s.title if hasattr(s, 'title') else getattr(s, 'article_title', ''),
            'category': s.category.name if s.category else 'Autre',
            'date': (s.reviewed_at or s.created_at).astimezone(datetime.timezone.utc).isoformat() if (s.reviewed_at or s.created_at) else '',
        })

    # === 7. ACTIVITÉ RÉCENTE ===
    recent = Submission.objects.filter(user=request.user).order_by('-created_at')[:20]
    recent_activities = []
    for e in recent:
        status_text = 'soumis' if e.status == Submission.STATUS_PENDING else ('approuvé' if e.status == Submission.STATUS_APPROVED else 'rejeté')
        recent_activities.append({
            'actor': request.user.get_full_name() or request.user.username, 
            'action': f"a {status_text}", 
            'title': getattr(e, 'title', ''), 
            'when': e.created_at.astimezone(datetime.timezone.utc).isoformat() if e.created_at else '',
            'status': e.status
        })

    return JsonResponse({
        # Graphique principal
        'dates': dates,
        'counts': counts,
        'total': total,
        'average': round(average, 2),
        'trend': trend,
        
        # Répartition par statut
        'status': {
            'En attente': pending_count,
            'Approuvé': approved_count,
            'Rejeté': rejected_count,
        },
        
        # Top catégories
        'top_categories': top_categories,
        
        # Temps moyen d'attente
        'approval_times': {
            'dates': approval_dates, 
            'values': approval_values,
            'daily_average': daily_avg_approvals
        },
        'approval_rate': approval_rate,
        
        # Articles approuvés
        'approved_articles': approved_articles,
        
        # Activité récente
        'recent_activities': recent_activities,
    })


@login_required
def user_dashboard_metrics(request):
    """Return persisted per-user metrics or recompute & persist on demand.

    - GET without params: return persisted metrics if present, otherwise status 'missing'
    - GET with ?refresh=1: recompute metrics for the authenticated user and persist them
    """
    user = request.user
    key = f'user_metrics_{user.id}'
    refresh = str(request.GET.get('refresh') or '').lower() in ('1', 'true', 'yes')
    try:
        if not refresh:
            m = DashboardMetric.objects.filter(key=key).first()
            if m:
                return JsonResponse({'status': 'ok', 'metrics': m.data})

        # compute per-user metrics (monthly last 12 months, avg approval days, summary)
        now = timezone.now().date()
        monthly = {}
        for i in range(11, -1, -1):
            total_month = (now.year * 12 + now.month - 1) - i
            y = total_month // 12
            mth = total_month % 12 + 1
            m_date = datetime.date(y, mth, 1)
            label = m_date.strftime('%Y-%m')
            cnt = Submission.objects.filter(user=user, created_at__year=m_date.year, created_at__month=m_date.month).count()
            monthly[label] = cnt

        # avg approval days
        avg_val = None
        try:
            avg_delta = Submission.objects.filter(user=user, status=Submission.STATUS_APPROVED).annotate(delta=ExpressionWrapper(F('reviewed_at') - F('created_at'), output_field=DurationField())).aggregate(avg=Avg('delta'))
            if avg_delta and avg_delta.get('avg'):
                avg_val = round(avg_delta['avg'].total_seconds() / 86400, 2)
        except Exception:
            avg_val = None

        # submissions summary
        summary = {
            'pending': Submission.objects.filter(user=user, status=Submission.STATUS_PENDING).count(),
            'approved': Submission.objects.filter(user=user, status=Submission.STATUS_APPROVED).count(),
            'rejected': Submission.objects.filter(user=user, status=Submission.STATUS_REJECTED).count(),
        }

        payload = {
            'monthly_articles': monthly,
            'avg_approval_days': avg_val,
            'submissions_summary': summary,
        }

        try:
            DashboardMetric.objects.update_or_create(key=key, defaults={'data': payload})
        except Exception:
            # persist errors shouldn't block returning the computed data
            pass

        return JsonResponse({'status': 'ok', 'metrics': payload})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


@staff_member_required
def admin_dashboard(request):
    """Page dashboard pour administrateurs."""
    total_submissions = Submission.objects.count()
    total_articles = Article.objects.count()
    total_pending = Submission.objects.filter(status=Submission.STATUS_PENDING).count()
    total_approved = Submission.objects.filter(status=Submission.STATUS_APPROVED).count()
    total_rejected = Submission.objects.filter(status=Submission.STATUS_REJECTED).count()
    total_likes = Article.objects.aggregate(total=Sum('likes_count_denorm'))['total'] or 0

    # Fetch persisted metrics (if available) to render initial values quickly
    monthly_articles = {}
    avg_approval_days = None
    submissions_summary = None
    try:
        m = DashboardMetric.objects.filter(key='monthly_articles').first()
        if m:
            monthly_articles = m.data or {}
    except Exception:
        monthly_articles = {}
    try:
        a = DashboardMetric.objects.filter(key='avg_approval_days').first()
        if a:
            avg_approval_days = a.data.get('value') if isinstance(a.data, dict) else None
    except Exception:
        avg_approval_days = None
    try:
        s = DashboardMetric.objects.filter(key='submissions_summary').first()
        if s:
            submissions_summary = s.data or None
    except Exception:
        submissions_summary = None

    return render(request, 'articles/admin_dashboard.html', {
        'total_submissions': total_submissions,
        'total_articles': total_articles,
        'total_pending': total_pending,
        'total_approved': total_approved,
        'total_rejected': total_rejected,
        'total_likes': total_likes,
        'metric_monthly_articles': monthly_articles,
        'metric_avg_approval_days': avg_approval_days,
        'metric_monthly_articles_list': sorted(list(monthly_articles.items()), reverse=True),
        'metric_monthly_articles_json': json.dumps(sorted(list(monthly_articles.items()), reverse=True)),
        'metric_submissions_summary': submissions_summary,
    })


@staff_member_required
def admin_dashboard_refresh(request):
    """Trigger recalculation of persisted metrics.

    Prefer to enqueue a Celery task; if Celery isn't available or task
    submission fails, fall back to running the management command
    synchronously.
    Returns JSON with either `queued` + `task_id` or result `ok`/`error`.
    """
    try:
        # Try to enqueue Celery task
        try:
            task = tasks.recalc_dashboard_counters_task.delay(True)
            return JsonResponse({'status': 'queued', 'task_id': getattr(task, 'id', None)})
        except Exception:
            # Celery not configured / task submission failed — fallback to sync call
            call_command('recalc_dashboard_counters', fix=True)
            return JsonResponse({'status': 'ok', 'mode': 'sync_fallback'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    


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

    # Calculate average and trend
    total = sum(counts) if counts else 0
    average = (total / len(counts)) if counts else 0
    mid = len(counts) // 2
    first_half = sum(counts[:mid]) if mid > 0 else 0
    second_half = sum(counts[mid:]) if mid < len(counts) else 0
    trend = 'up' if second_half > first_half else ('down' if second_half < first_half else 'stable')

    # Status distribution
    choice_map = dict(Submission.STATUS_CHOICES)
    status_counts_qs = Submission.objects.values('status').annotate(count=Count('pk'))
    status_map = {choice_map.get(item['status'], item['status']): item['count'] for item in status_counts_qs}

    active_users = Submission.objects.filter(created_at__date__gte=start, created_at__date__lte=end).values('user').distinct().count()

    top_cats_qs = Submission.objects.filter(category__isnull=False).values('category__name').annotate(count=Count('id')).order_by('-count')[:5]
    top_categories = [{'name': c['category__name'] or 'Autre', 'count': c['count']} for c in top_cats_qs]

    total_likes = Article.objects.aggregate(total=Sum('likes_count_denorm'))['total'] or 0
    top_liked_articles = []
    for a in Article.objects.order_by('-likes_count_denorm')[:10]:
        top_liked_articles.append({'title': a.title, 'likes': a.likes_count_denorm, 'category': a.category.name if a.category else 'Autre', 'date': a.created_at.astimezone(datetime.timezone.utc).isoformat() if a.created_at else ''})

    top_users = []
    for u in Submission.objects.values('user_id', 'user__username').annotate(submissions=Count('id')).order_by('-submissions')[:10]:
        top_users.append({'user_id': u['user_id'], 'username': u['user__username'], 'submissions': u['submissions'], 'approved': Submission.objects.filter(user_id=u['user_id'], status=Submission.STATUS_APPROVED).count()})

    pending_count = Submission.objects.filter(status=Submission.STATUS_PENDING).count()
    articles_this_month = Article.objects.filter(created_at__month=timezone.now().month, created_at__year=timezone.now().year).count()

    total_approved = Submission.objects.filter(status=Submission.STATUS_APPROVED).count()
    total_subs = Submission.objects.count() or 1
    approval_rate = round((total_approved / total_subs) * 100, 2)

    # Approval times (avg delta per day)
    approval_dates = []
    approval_values = []
    for i in range(days):
        day = start + timedelta(days=i)
        approval_dates.append(day.strftime('%Y-%m-%d'))
        reviewed = Submission.objects.filter(reviewed_at__date=day, status=Submission.STATUS_APPROVED).annotate(delta=ExpressionWrapper(F('reviewed_at') - F('created_at'), output_field=DurationField())).aggregate(avg=Avg('delta'))
        avg = reviewed.get('avg')
        if avg is None:
            approval_values.append(None)
        else:
            approval_values.append(round(avg.total_seconds() / 86400, 2))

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
        recent_activities.append({
            'actor': actor,
            'action': action,
            'title': getattr(e, 'title', ''),
            'when': e.created_at.astimezone(datetime.timezone.utc).isoformat() if e.created_at else ''
        })
        if len(recent_activities) >= 20:
            break

    return JsonResponse({
        'dates': dates,
        'counts': counts,
        'status': status_map,
        'average': round(average, 2),
        'trend': trend,
        'active_users': active_users,
        'top_categories': top_categories,
        'total_likes': total_likes,
        'top_liked_articles': top_liked_articles,
        'top_users': top_users,
        'pending_count': pending_count,
        'articles_this_month': articles_this_month,
        'approval_rate': approval_rate,
        'approval_times': {'dates': approval_dates, 'values': approval_values},
        'recent_activities': recent_activities,
    })


@staff_member_required
def admin_dashboard_metrics(request):
    """Return persisted dashboard metrics as JSON (monthly, avg approval, submissions summary)."""
    try:
        from django.forms.models import model_to_dict
        result = {}
        m = DashboardMetric.objects.filter(key='monthly_articles').first()
        result['monthly_articles'] = m.data if m else {}
        a = DashboardMetric.objects.filter(key='avg_approval_days').first()
        result['avg_approval_days'] = a.data.get('value') if (a and isinstance(a.data, dict)) else None
        s = DashboardMetric.objects.filter(key='submissions_summary').first()
        result['submissions_summary'] = s.data if s else None
        return JsonResponse({'status': 'ok', 'metrics': result})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


@staff_member_required
def admin_dashboard_metrics_period(request):
    """Return dashboard metrics (counts, active users, average) for a given period (days).

    This wraps the existing `admin_dashboard_data` handler but ensures only
    the persisted metrics relevant for the UI are returned along with period-specific stats.
    Query params: `days` (int).
    """
    try:
        try:
            days = int(request.GET.get('days', 30))
        except (ValueError, TypeError):
            days = 30
        days = max(7, min(days, 365))

        # Reuse admin_dashboard_data logic by making a shallow copy of GET with days
        q = request.GET.copy()
        q['days'] = str(days)
        request.GET = q
        # admin_dashboard_data already returns a JsonResponse with keys we need
        base_resp = admin_dashboard_data(request)
        # base_resp is a JsonResponse; convert to dict
        data = base_resp.json() if hasattr(base_resp, 'json') else base_resp.content

        # include persisted metrics too
        m = DashboardMetric.objects.filter(key='monthly_articles').first()
        a = DashboardMetric.objects.filter(key='avg_approval_days').first()
        s = DashboardMetric.objects.filter(key='submissions_summary').first()

        return JsonResponse({
            'status': 'ok',
            'period_days': days,
            'live': data,
            'persisted': {
                'monthly_articles': m.data if m else {},
                'avg_approval_days': a.data.get('value') if (a and isinstance(a.data, dict)) else None,
                'submissions_summary': s.data if s else None,
            }
        })
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
