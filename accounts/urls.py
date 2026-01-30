from django.urls import path
from .views import SignUpView, profile, profile_update, custom_logout, profile_preferences_toggle
from .views import set_timezone

app_name = 'accounts'

urlpatterns = [
    path('signup/', SignUpView.as_view(), name='signup'),
    path('profile/', profile, name='profile'),
    path('profile/update/', profile_update, name='profile_update'),
    path('profile/preferences/toggle/', profile_preferences_toggle, name='profile_preferences_toggle'),
    path('profile/set-timezone/', set_timezone, name='profile_set_timezone'),
    path('logout/', custom_logout, name='logout'),
]
