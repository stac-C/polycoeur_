from django.views import View
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserUpdateForm, ProfileUpdateForm, ContactUpdateForm
from .forms import SignUpForm
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
import json
from django.views.decorators.http import require_POST
from django.utils.decorators import method_decorator
from django.utils import timezone as dj_timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError



class SignUpView(View):
    template_name = 'registration/signup.html'

    def get(self, request):
        form = SignUpForm()
        return render(request, self.template_name, {'form': form}) # type: ignore

    def post(self, request):
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Authentifier l'utilisateur après création
            raw_password = form.cleaned_data.get('password1')
            user = authenticate(username=user.username, password=raw_password)
            if user:
                login(request, user)
                messages.success(request, 'Votre compte a été créé avec succès ! Bienvenue !')
                return redirect('home') # type: ignore
            else:
                messages.error(request, 'Une erreur est survenue lors de l\'authentification.')
        return render(request, self.template_name, {
            'form': form,
            'title': 'Inscription'
        }) # type: ignore


@login_required
def profile(request):
    return render(request, 'accounts/profile.html') # type: ignore


@login_required
def profile_preferences_toggle(request):
    """AJAX endpoint to toggle simple boolean preferences on the Profile model.
    Expects JSON body: {"pref": "receive_newsletter", "value": true}
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

    try:
        data = json.loads(request.body.decode('utf-8'))
        pref = data.get('pref')
        value = data.get('value')
    except Exception:
        return JsonResponse({'error': 'Payload invalide'}, status=400)

    allowed = {'receive_newsletter', 'email_notifications', 'dark_mode'}
    if pref not in allowed:
        return JsonResponse({'error': 'Préférence inconnue'}, status=400)

    profile = request.user.profile
    setattr(profile, pref, bool(value))
    profile.save(update_fields=[pref])
    return JsonResponse({'ok': True, 'pref': pref, 'value': getattr(profile, pref)})


@login_required
def profile_update(request):
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=request.user.profile
        )
        contact_form = ContactUpdateForm(
            request.POST,
            instance=request.user.contact
        )

        if user_form.is_valid() and profile_form.is_valid() and contact_form.is_valid():
            user_form.save()
            profile_form.save()
            contact_form.save()
            messages.success(request, 'Votre profil a été mis à jour avec succès!')
            return redirect('accounts:profile') # type: ignore
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=request.user.profile)
        contact_form = ContactUpdateForm(instance=request.user.contact)

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'contact_form': contact_form
    }
    return render(request, 'accounts/profile_update.html', context) # type: ignore


@login_required
def custom_logout(request):
    logout(request)
    messages.success(request, 'Vous avez été déconnecté avec succès.')
    return redirect('login') # type: ignore


@login_required
@require_POST
def set_timezone(request):
    """AJAX endpoint to set the user's timezone (IANA string).
    Expects JSON: {"timezone": "Europe/Paris"}
    """
    try:
        data = json.loads(request.body.decode('utf-8'))
        tz = data.get('timezone')
    except Exception:
        return JsonResponse({'error': 'Payload invalide'}, status=400)

    if not tz:
        return JsonResponse({'error': 'timezone missing'}, status=400)

    # Validate timezone
    try:
        ZoneInfo(tz)
    except Exception:
        return JsonResponse({'error': 'Timezone invalide'}, status=400)

    profile = request.user.profile
    profile.timezone = tz
    profile.save(update_fields=['timezone'])
    # Also set cookie on response via client-side if needed
    return JsonResponse({'ok': True, 'timezone': tz})
