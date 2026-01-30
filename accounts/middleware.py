from django.utils import timezone
from django.conf import settings

class TimezoneMiddleware:
    """Activate timezone per request.

    Priority: must run after AuthenticationMiddleware so request.user is available.
    It uses, in order of preference:
      - request.user.profile.timezone (if authenticated and profile exists)
      - cookie 'django_timezone' (if set)
      - settings.TIME_ZONE fallback
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        tzname = None
        user = getattr(request, 'user', None)
        if user and getattr(user, 'is_authenticated', False):
            try:
                profile = getattr(user, 'profile', None)
                if profile and getattr(profile, 'timezone', None):
                    tzname = profile.timezone
            except Exception:
                tzname = None

        if not tzname:
            tzname = request.COOKIES.get('django_timezone')

        if not tzname:
            tzname = getattr(settings, 'TIME_ZONE', 'UTC')

        try:
            timezone.activate(tzname)
        except Exception:
            # Fallback to default
            timezone.activate(getattr(settings, 'TIME_ZONE', 'UTC'))

        response = self.get_response(request)
        return response
