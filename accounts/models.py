from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True, default='default/default-avatar.png')
    bio = models.TextField(max_length=500, blank=True)
    date_naissance = models.DateField(null=True, blank=True)
    genre = models.CharField(max_length=10, choices=[
        ('M', 'Masculin'),
        ('F', 'Féminin'),
        ('A', 'Autre')
    ], blank=True)
    # Preferences
    receive_newsletter = models.BooleanField(default=True)
    email_notifications = models.BooleanField(default=True)
    dark_mode = models.BooleanField(default=False)
    # Timezone (IANA name, e.g. Europe/Paris). Default UTC for DB storage.
    timezone = models.CharField(max_length=64, default='UTC', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Profil de {self.user.username}'
        
    @property
    def avatar_url(self):
        if self.avatar and hasattr(self.avatar, 'url'):
            return self.avatar.url
        return '/media/default/default-avatar.png'

class Contact(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    telephone = models.CharField(max_length=15, blank=True)
    adresse = models.TextField(blank=True)
    ville = models.CharField(max_length=100, blank=True)
    pays = models.CharField(max_length=100, blank=True)
    code_postal = models.CharField(max_length=10, blank=True)
    urgence_nom = models.CharField(max_length=100, blank=True, verbose_name="Nom du contact d'urgence")
    urgence_telephone = models.CharField(max_length=15, blank=True, verbose_name="Téléphone du contact d'urgence")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Contact de {self.user.username}'

# Signal pour créer automatiquement Profile et Contact à la création d'un User
@receiver(post_save, sender=User)
def create_user_profile_and_contact(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
        Contact.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile_and_contact(sender, instance, **kwargs):
    try:
        if not hasattr(instance, 'profile'):
            Profile.objects.create(user=instance)
        if not hasattr(instance, 'contact'):
            Contact.objects.create(user=instance)
        instance.profile.save()
        instance.contact.save()
    except Exception:
        pass  # Gérer silencieusement les erreurs pendant la migration