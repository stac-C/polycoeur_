from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, DetailView
from django.db.models import Count
from .models import Article, Category
from .models import Submission, NewsletterSubscriber
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils.decorators import method_decorator
from django.views import View
from django.shortcuts import redirect
from .forms import SubmissionForm, NewsletterSubscribeForm
from django.urls import reverse
from django.http import HttpResponseForbidden, HttpResponse
from django.contrib import messages
from django.core.mail import send_mail
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.contrib.auth import get_user_model
from django.core import serializers
from django.contrib.auth.models import User
from django.utils import timezone
from django.conf import settings
import json
from .models_notification import Notification
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer


class ArticleListView(ListView):
    model = Article
    template_name = 'articles/article_list.html'
    context_object_name = 'articles'
    paginate_by = 10

    def get_queryset(self):
        # optimize queries: select category, prefetch likes
        # likes_count is now a denormalized field (updated via signals)
        qs = Article.objects.select_related('category').prefetch_related('liked_by')
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # categories with article counts for the sidebar
        context['categories'] = Category.objects.annotate(num_articles=Count('articles')).order_by('-num_articles')
        # Provide a set of article ids liked by the current user to avoid per-card queries in templates
        user = getattr(self.request, 'user', None)
        if user and user.is_authenticated:
            liked_ids = set(user.liked_articles.values_list('pk', flat=True))
            context['liked_set'] = liked_ids
        else:
            context['liked_set'] = set()
        return context


class CategoryArticleListView(ListView):
    template_name = 'articles/category_article_list.html'
    context_object_name = 'articles'
    paginate_by = 10

    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['category_slug'])
        # Optimize queries like ArticleListView
        qs = Article.objects.filter(category=self.category).select_related('category').prefetch_related('liked_by')
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        context['categories'] = Category.objects.annotate(num_articles=Count('articles')).order_by('-num_articles')
        # Provide liked_set for the current user to avoid per-card queries
        user = getattr(self.request, 'user', None)
        if user and user.is_authenticated:
            liked_ids = set(user.liked_articles.values_list('pk', flat=True))
            context['liked_set'] = liked_ids
        else:
            context['liked_set'] = set()
        return context


class ArticleDetailView(DetailView):
    model = Article
    template_name = 'articles/article_detail.html'
    context_object_name = 'article'
    slug_url_kwarg = 'article_slug'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # keep categories in sidebar for consistency
        context['categories'] = Category.objects.annotate(num_articles=Count('articles')).order_by('-num_articles')
        # whether current user liked this article (avoid template querying the M2M)
        user = getattr(self.request, 'user', None)
        article = self.get_object()
        context['user_liked'] = False
        if user and user.is_authenticated:
            context['user_liked'] = article.liked_by.filter(pk=user.pk).exists()
        return context


@login_required
def submit_article(request):
    # only non-staff users should submit via public form
    if request.user.is_staff:
        return HttpResponseForbidden('Administrateurs ne peuvent pas soumettre ici.')

    if request.method == 'POST':
        form = SubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            sub = form.save(commit=False)
            sub.user = request.user
            sub.save()

            # Notify staff by email
            User = get_user_model()
            staff_emails = list(User.objects.filter(is_staff=True, is_active=True).values_list('email', flat=True))
            if staff_emails:
                try:
                    subject = f"Nouvelle soumission d'article : {sub.title}"
                    admin_url = request.build_absolute_uri(reverse('articles:admin_pending'))
                    message = f"L'utilisateur {request.user.get_full_name() or request.user.username} a soumis un article:\n\nTitre: {sub.title}\n\nVoir les soumissions en attente: {admin_url}\n"
                    send_mail(subject, message, None, staff_emails, fail_silently=True)
                except Exception:
                    # don't break the user flow on mail error
                    pass

            messages.success(request, 'Votre soumission a été envoyée. Un administrateur la validera prochainement.')
            return redirect('articles:submission_list')
    else:
        form = SubmissionForm()

    return render(request, 'articles/submission_form.html', {'form': form})


@login_required
def submission_list(request):
    submissions = Submission.objects.filter(user=request.user)
    return render(request, 'articles/submission_list.html', {'submissions': submissions})


def staff_required(view_func):
    return user_passes_test(lambda u: u.is_active and u.is_staff)(view_func)


@method_decorator(staff_required, name='dispatch')
class AdminPendingList(View):
    def get(self, request):
        pending = Submission.objects.filter(status=Submission.STATUS_PENDING)
        return render(request, 'articles/admin_pending_list.html', {'pending': pending})


@staff_required
def export_database(request):
    """Export all database models to JSON file."""
    # Modèles à exporter
    models = [Article, Category, Submission, User]
    data = {}
    
    for model in models:
        data[model.__name__] = json.loads(
            serializers.serialize('json', model.objects.all())
        )
    
    # Générer le nom du fichier avec la date
    filename = f"polycoeur_export_{timezone.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    response = HttpResponse(
        json.dumps(data, indent=2, ensure_ascii=False),
        content_type='application/json'
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


@staff_required
def admin_preview(request, pk):
    """
    Affiche une prévisualisation détaillée d'une soumission pour que les admins
    puissent lire le contenu et décider d'approuver ou rejeter.
    """
    sub = get_object_or_404(Submission, pk=pk)
    # Fournir éventuellement les catégories pour la barre latérale cohérente
    categories = Category.objects.annotate(num_articles=Count('articles')).order_by('-num_articles')
    return render(request, 'articles/admin_preview.html', {'submission': sub, 'categories': categories})


def admin_approve(request, pk):
    sub = get_object_or_404(Submission, pk=pk)
    if request.method == 'POST':
        # Récupérer le titre original pour l'email
        original_title = sub.title
        # Approve: create Article from submission and mark submission approved
            # ensure a unique slug to avoid IntegrityError on duplicate titles
        from django.utils.text import slugify
        base_slug = slugify(sub.title)
        unique_slug = base_slug
        counter = 1
        while Article.objects.filter(slug=unique_slug).exists():
            unique_slug = f"{base_slug}-{counter}"
            counter += 1

        # Use the category chosen by the submitter if provided, otherwise fall back to a default
        target_category = sub.category or Category.objects.first() or Category.objects.create(name='Général', slug='general')

        article = Article.objects.create(
            title=sub.title,
            slug=unique_slug,
            category=target_category,
            content=sub.description,
            image=sub.image,
        )
        sub.status = Submission.STATUS_APPROVED
        sub.reviewer = request.user
        sub.reviewed_at = timezone.now()
        sub.save()

        # Créer une notification pour l'auteur
        Notification.objects.create(
            user=sub.user,
            type='article_approved',
            message=f'Votre article "{original_title}" a été approuvé et publié.',
            related_submission=sub
        )

        # Envoyer un email de notification
        try:
            subject = 'Votre article a été approuvé !'
            article_url = request.build_absolute_uri(
                reverse('articles:article_detail', kwargs={'article_slug': article.slug})
            )
            message = f"""Bonjour {sub.user.get_full_name() or sub.user.username},

Nous avons le plaisir de vous informer que votre article "{original_title}" a été approuvé et publié !

Vous pouvez le consulter ici : {article_url}

Merci de votre contribution !

L'équipe PolyCoeur"""
            
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [sub.user.email],
                fail_silently=True
            )
            messages.success(request, f"L'article '{original_title}' a été approuvé et l'auteur a été notifié.")
        except Exception as e:
            messages.warning(request, "L'article a été approuvé mais l'email de notification n'a pas pu être envoyé.")

        return redirect(reverse('articles:admin_pending'))
    return render(request, 'articles/admin_confirm.html', {'submission': sub, 'action': 'approve'})


@login_required
@require_POST
def like_article(request, article_slug):
    """Toggle like for the current user on the given article. Returns JSON."""
    import logging
    logger = logging.getLogger(__name__)
    
    user = request.user
    article = get_object_or_404(Article, slug=article_slug)
    logger.info(f"[LIKE] User {user.username} toggling like on article '{article.slug}'")
    
    if article.liked_by.filter(pk=user.pk).exists():
        article.liked_by.remove(user)
        liked = False
        logger.info(f"[LIKE] Removed like - count before: {article.likes_count_denorm}")
    else:
        article.liked_by.add(user)
        liked = True
        logger.info(f"[LIKE] Added like - count before: {article.likes_count_denorm}")
    
    # Rafraîchir l'article pour obtenir la valeur dénormalisée mise à jour par le signal
    article.refresh_from_db()
    logger.info(f"[LIKE] Final count: {article.likes_count_denorm}, liked={liked}")
    # Broadcast update to websocket group for this article so other clients can update in real-time
    try:
        channel_layer = get_channel_layer()
        group_name = f"article_{article.slug}"
        async_to_sync(channel_layer.group_send)(
            group_name,
            {
                'type': 'likes.update',
                'slug': article.slug,
                'likes_count': article.likes_count,
            }
        )
    except Exception:
        # Non-fatal: if channels not configured or broadcast fails, ignore
        pass

    return JsonResponse({'liked': liked, 'likes_count': article.likes_count})


@staff_required
def admin_reject(request, pk):
    sub = get_object_or_404(Submission, pk=pk)
    if request.method == 'POST':
        original_title = sub.title
        sub.status = Submission.STATUS_REJECTED
        sub.reviewer = request.user
        sub.reviewed_at = timezone.now()
        sub.save()

        # Créer une notification pour l'auteur
        Notification.objects.create(
            user=sub.user,
            type='article_rejected',
            message=f'Votre article "{original_title}" n\'a pas été retenu.',
            related_submission=sub
        )

        # Envoyer un email de notification
        try:
            subject = 'Statut de votre soumission d\'article'
            submissions_url = request.build_absolute_uri(reverse('articles:submission_list'))
            message = f"""Bonjour {sub.user.get_full_name() or sub.user.username},

Nous avons examiné votre article "{original_title}" mais celui-ci n'a malheureusement pas été retenu.

Vous pouvez soumettre un nouvel article ici : {submissions_url}

Cordialement,
L'équipe PolyCoeur"""
            
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [sub.user.email],
                fail_silently=True
            )
            messages.success(request, f"L'article '{original_title}' a été rejeté et l'auteur a été notifié.")
        except Exception as e:
            messages.warning(request, "L'article a été rejeté mais l'email de notification n'a pas pu être envoyé.")

        return redirect(reverse('articles:admin_pending'))
    return render(request, 'articles/admin_confirm.html', {'submission': sub, 'action': 'reject'})


def subscribe_newsletter(request):
    """
    Newsletter subscription view: handles GET (display form) and POST (save subscriber + send confirmation email).
    """
    if request.method == 'POST':
        form = NewsletterSubscribeForm(request.POST)
        if form.is_valid():
            subscriber = form.save(commit=False)
            # Mark inactive until confirmed
            subscriber.is_active = False
            subscriber.save()

            # generate token if needed
            subscriber.generate_confirmation_token()

            # build confirmation absolute URL
            confirm_url = request.build_absolute_uri(
                reverse('articles:subscribe_confirm', args=[subscriber.confirmation_token])
            )

            # prepare email templates
            subject = "Confirmez votre abonnement à la newsletter"
            context = {'subscriber': subscriber, 'confirm_url': confirm_url}
            text_message = render_to_string('emails/newsletter_confirmation.txt', context)
            html_message = render_to_string('emails/newsletter_confirmation.html', context)

            # send email with HTML alternative
            msg = EmailMultiAlternatives(subject, text_message, settings.DEFAULT_FROM_EMAIL, [subscriber.email])
            msg.attach_alternative(html_message, 'text/html')
            try:
                msg.send()
                messages.success(request, f"Un email de confirmation a été envoyé à {subscriber.email}. Cliquez sur le lien pour confirmer l'abonnement.")
            except Exception:
                messages.warning(request, "Inscription enregistrée mais l'email de confirmation n'a pas pu être envoyé.")

            return redirect('articles:subscribe_success')
    else:
        form = NewsletterSubscribeForm()
    
    return render(request, 'articles/subscribe.html', {'form': form})


def subscribe_success(request):
    """Display success page after newsletter subscription."""
    return render(request, 'articles/subscribe_success.html')


def subscribe_confirm(request, token):
    """Confirm subscription when the user clicks the link in the email."""
    try:
        subscriber = NewsletterSubscriber.objects.get(confirmation_token=token)
    except NewsletterSubscriber.DoesNotExist:
        messages.error(request, "Lien de confirmation invalide ou expiré.")
        return redirect('articles:subscribe')

    subscriber.mark_confirmed()
    messages.success(request, "Votre abonnement est confirmé — merci !")
    return render(request, 'articles/subscribe_success.html', {'confirmed': True, 'subscriber': subscriber})
