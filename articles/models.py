from django.db import models
from django.utils.text import slugify
import secrets
from django.utils import timezone
from django.conf import settings

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    
    class Meta:
        verbose_name_plural = "categories"
    
    def save(self, *args, **kwargs):
        """
        Génère automatiquement un `slug` unique à partir du `name` si le slug
        est absent ou si le nom a changé. Ceci évite une IntegrityError lors
        des mises à jour quand le slug calculé existe déjà.
        """
        base = slugify(self.name) if self.name else ''
        if not base:
            # fallback to existing slug behavior
            super().save(*args, **kwargs)
            return

        # Only regenerate slug if it's empty or doesn't match the slugified name
        regenerate = not self.slug or self.slug != base

        if regenerate:
            unique_slug = base
            counter = 1
            # exclude current instance when checking uniqueness to allow updating the same object
            while Category.objects.filter(slug=unique_slug).exclude(pk=self.pk).exists():
                unique_slug = f"{base}-{counter}"
                counter += 1
            self.slug = unique_slug

        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name

class Article(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='articles')
    content = models.TextField()
    image = models.ImageField(upload_to='articles/', help_text="Image illustrant l'article", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # users who liked this article
    liked_by = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='liked_articles', blank=True)
    # denormalized like count for performance (updated via signals)
    likes_count_denorm = models.IntegerField(default=0, editable=False, help_text="Nombre de likes (dénormalisé)")
    
    class Meta:
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.title

    @property
    def likes_count(self):
        # Return denormalized count (more efficient than querying the M2M)
        return self.likes_count_denorm


class Submission(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'En attente'),
        (STATUS_APPROVED, 'Approuvé'),
        (STATUS_REJECTED, 'Rejeté'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='submissions')
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, blank=True)
    description = models.TextField()
    image = models.ImageField(upload_to='submissions/')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(default=timezone.now)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='reviewed_submissions')
    # Optional category selected by the author at submission time
    category = models.ForeignKey(Category, null=True, blank=True, on_delete=models.SET_NULL, related_name='submissions')

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.status})"


class NewsletterSubscriber(models.Model):
    """Model to store newsletter subscribers with email and optional name."""
    email = models.EmailField(unique=True, db_collation='utf8mb3_unicode_ci', max_length=100)
    name = models.CharField(max_length=150, blank=True)
    date_joined = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True, help_text="Désinscription (false = unsubscribed)")
    # Confirmation token + timestamp for email confirmation flow
    confirmation_token = models.CharField(max_length=64, unique=True, blank=True, null=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-date_joined']
    
    def __str__(self):
        return f"{self.name or self.email}"

    def generate_confirmation_token(self):
        if not self.confirmation_token:
            # url-safe token
            self.confirmation_token = secrets.token_urlsafe(24)
            # Save only token to avoid updating other fields
            self.save(update_fields=['confirmation_token'])

    def mark_confirmed(self):
        self.confirmed_at = timezone.now()
        self.is_active = True
        # clear token to prevent reuse
        self.confirmation_token = ''
        self.save(update_fields=['confirmed_at', 'is_active', 'confirmation_token'])


class DashboardMetric(models.Model):
    """Simple key/value store for storing computed dashboard metrics.

    Stored as JSON in `data` so we can persist complex structures like
    monthly breakdowns or averages without changing the schema.
    """
    key = models.CharField(max_length=100, unique=True)
    data = models.JSONField()
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Dashboard Metric'
        verbose_name_plural = 'Dashboard Metrics'

    def __str__(self):
        return f"{self.key} @ {self.updated_at.isoformat()}"
