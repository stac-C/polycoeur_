from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from django.db.models import Q

User = get_user_model()


class EmailBackend(ModelBackend):
    """Authentifier par nom d'utilisateur OU par adresse email.

    Le formulaire continue d'envoyer la valeur dans le champ `username` (par
    défaut). Cette méthode tente d'abord de retrouver l'utilisateur par
    username (case-insensitive). Si aucun utilisateur n'est trouvé, elle
    tente une recherche par email (case-insensitive).
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None:
            username = kwargs.get('email')

        if username is None or password is None:
            return None

        # Chercher un utilisateur soit par username, soit par email
        try:
            user = User.objects.get(Q(username__iexact=username) | Q(email__iexact=username))
        except User.DoesNotExist:
            return None
        except User.MultipleObjectsReturned:
            # Peu probable si vos emails sont uniques. Si plusieurs comptes ont
            # la même valeur (par exemple plusieurs utilisateurs partagent la
            # même email), privilégier la correspondance exacte sur username,
            # sinon prendre le premier utilisateur trouvé par email.
            qs = User.objects.filter(Q(username__iexact=username) | Q(email__iexact=username)).order_by('id')
            if not qs.exists():
                return None
            # Si un username correspond exactement, le choisir
            exact_username = qs.filter(username__iexact=username).first()
            user = exact_username or qs.first()

        # Utiliser la vérification de mot de passe fournie par Django
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
