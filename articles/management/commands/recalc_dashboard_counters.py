from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from datetime import datetime
from articles.models import Article, Submission, DashboardMetric
from django.db.models import Avg, ExpressionWrapper, F, DurationField

class Command(BaseCommand):
    help = "Recalculate denormalized dashboard counters (likes_count_denorm, etc.)"

    def add_arguments(self, parser):
        parser.add_argument('--fix', action='store_true', help='Apply changes to database (default: print only)')
        parser.add_argument('--limit', type=int, default=0, help='Limit number of articles to process (0 = all)')

    def handle(self, *args, **options):
        apply_changes = options.get('fix', False)
        limit = int(options.get('limit') or 0)

        self.stdout.write('Starting recalculation of dashboard counters...')

        qs = Article.objects.all().order_by('pk')
        if limit > 0:
            qs = qs[:limit]

        total = qs.count()
        updated = 0

        # Recalculate likes_count_denorm for articles
        self.stdout.write(f'Checking likes_count_denorm for {total} articles')
        with transaction.atomic():
            for idx, a in enumerate(qs, start=1):
                # compute actual count
                actual = a.liked_by.count()
                if a.likes_count_denorm != actual:
                    self.stdout.write(f'[{idx}/{total}] Article id={a.pk} "{a.title[:40]}..." : {a.likes_count_denorm} -> {actual}')
                    if apply_changes:
                        Article.objects.filter(pk=a.pk).update(likes_count_denorm=actual)
                        updated += 1
                else:
                    # keep silent for unchanged items to reduce noise
                    pass

        # Additional submission stats
        pending = Submission.objects.filter(status=Submission.STATUS_PENDING).count()
        approved = Submission.objects.filter(status=Submission.STATUS_APPROVED).count()
        rejected = Submission.objects.filter(status=Submission.STATUS_REJECTED).count()

        # Compute monthly articles (last 12 months)
        now = timezone.now()
        monthly = {}
        for i in range(0, 12):
            # compute target month/year by subtracting i months
            m = now.month - i
            ty = now.year
            while m <= 0:
                m += 12
                ty -= 1
            count = Article.objects.filter(created_at__year=ty, created_at__month=m).count()
            key = f"{ty}-{m:02d}"
            monthly[key] = count

        # Average approval time (days) for approved submissions with reviewed_at
        approved_qs = Submission.objects.filter(status=Submission.STATUS_APPROVED, reviewed_at__isnull=False)
        avg_delta = approved_qs.annotate(delta=ExpressionWrapper(F('reviewed_at') - F('created_at'), output_field=DurationField())).aggregate(avg=Avg('delta'))
        avg_td = avg_delta.get('avg')
        avg_approval_days = None
        if avg_td is not None:
            # avg_td is a datetime.timedelta
            avg_approval_days = round(avg_td.total_seconds() / 86400.0, 2)

        self.stdout.write('')
        self.stdout.write('Submissions summary:')
        self.stdout.write(f'  Pending: {pending}')
        self.stdout.write(f'  Approved: {approved}')
        self.stdout.write(f'  Rejected: {rejected}')
        self.stdout.write('')
        self.stdout.write('Monthly articles (last 12 months):')
        for k, v in sorted(monthly.items(), reverse=True):
            self.stdout.write(f'  {k}: {v}')
        self.stdout.write('')
        self.stdout.write(f'Average approval time (days): {avg_approval_days if avg_approval_days is not None else "N/A"}')

        # Persist metrics if requested
        if apply_changes:
            # Save monthly and avg into DashboardMetric entries
            DashboardMetric.objects.update_or_create(key='monthly_articles', defaults={'data': monthly})
            DashboardMetric.objects.update_or_create(key='avg_approval_days', defaults={'data': {'value': avg_approval_days}})
            DashboardMetric.objects.update_or_create(key='submissions_summary', defaults={'data': {'pending': pending, 'approved': approved, 'rejected': rejected}})
            if updated:
                self.stdout.write(self.style.SUCCESS(f'Applied updates to {updated} article(s).'))
            self.stdout.write(self.style.SUCCESS('Saved metrics to DashboardMetric.'))
        else:
            self.stdout.write(self.style.WARNING('No DB writes performed. Re-run with `--fix` to persist metrics and updates.'))

        self.stdout.write(self.style.SUCCESS('Recalculation finished.'))
