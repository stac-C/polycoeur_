"""
URL configuration for polycoeur project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from accounts.forms import LoginForm

urlpatterns = [
    path('admin/', admin.site.urls),
    # notre app accounts pour l'inscription (doit être avant les URLs auth pour permettre d'écraser logout)
    path('accounts/', include('accounts.urls', namespace='accounts')),
    # Override the login view so we can use a custom AuthenticationForm
    path('accounts/login/', auth_views.LoginView.as_view(
        template_name='registration/login.html',
        authentication_form=LoginForm
    ), name='login'),
    # pages d'auth (logout/password reset) fournies par django (login overridden above)
    path('accounts/', include('django.contrib.auth.urls')),
    # URLs pour les articles
    path('articles/', include('articles.urls', namespace='articles')),
    # pages statiques simples
    path('about/', TemplateView.as_view(template_name='about.html'), name='about'),
    path('donation/', TemplateView.as_view(template_name='donation.html'), name='donation'),
    path('privacy/', TemplateView.as_view(template_name='privacy.html'), name='privacy'),
    path('terms/', TemplateView.as_view(template_name='terms.html'), name='terms'),
    path('contact/', TemplateView.as_view(template_name='contact.html'), name='contact'),
    # page d'accueil
    path('', TemplateView.as_view(template_name='index.html'), name='home'),
]


urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
