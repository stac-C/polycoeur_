from django.contrib import admin
from django.utils.html import format_html
from .models import Article, Category, NewsletterSubscriber


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'image_preview', 'created_at', 'updated_at')
    list_filter = ('category', 'created_at', 'updated_at')
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ('title', 'content')
    # date_hierarchy desactivé car problème de timezone MySQL sur Windows
    # date_hierarchy = 'created_at'
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-height:60px; object-fit:cover;" />', obj.image.url)
        return "-"

    image_preview.short_description = 'Aperçu'


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'name', 'is_active', 'date_joined', 'confirmed_at')
    list_filter = ('is_active', 'date_joined', 'confirmed_at')
    search_fields = ('email', 'name')
    readonly_fields = ('date_joined', 'confirmed_at')
    # date_hierarchy desactivé car problème de timezone MySQL sur Windows
    # date_hierarchy = 'date_joined'
    actions = ['mark_active', 'mark_inactive']

    def mark_active(self, request, queryset):
        count = queryset.update(is_active=True)
        self.message_user(request, f"{count} abonné(s) marqué(s) comme actif(s).")
    mark_active.short_description = "Marquer comme abonné"

    def mark_inactive(self, request, queryset):
        count = queryset.update(is_active=False)
        self.message_user(request, f"{count} abonné(s) marqué(s) comme inactif(s).")
    mark_inactive.short_description = "Marquer comme désabonné"
