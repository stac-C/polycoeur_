from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from .models import Profile, Contact
from django.contrib.auth.forms import AuthenticationForm

from django.utils.translation import gettext_lazy as _

User = get_user_model()


class SignUpForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        label='Email',
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    username = forms.CharField(
        label='Nom d\'utilisateur',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    password1 = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )
    password2 = forms.CharField(
        label='Confirmer le mot de passe',
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email and User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Un compte avec cet e-mail existe déjà.")
        return email


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['avatar', 'bio', 'date_naissance', 'genre']
        widgets = {
            'date_naissance': forms.DateInput(attrs={'type': 'date'}),
        }


class ContactUpdateForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ['telephone', 'adresse', 'ville', 'pays', 'code_postal',
                 'urgence_nom', 'urgence_telephone']
        
    def clean_telephone(self):
        telephone = self.cleaned_data.get('telephone')
        if telephone:
            # Supprimer les espaces et caractères non numériques
            telephone = ''.join(filter(str.isdigit, telephone))
            if len(telephone) < 8 or len(telephone) > 15:
                raise forms.ValidationError("Le numéro de téléphone doit contenir entre 8 et 15 chiffres.")
        return telephone

    def clean_urgence_telephone(self):
        urgence_telephone = self.cleaned_data.get('urgence_telephone')
        if urgence_telephone:
            # Supprimer les espaces et caractères non numériques
            urgence_telephone = ''.join(filter(str.isdigit, urgence_telephone))
            if len(urgence_telephone) < 8 or len(urgence_telephone) > 15:
                raise forms.ValidationError("Le numéro de téléphone d'urgence doit contenir entre 8 et 15 chiffres.")
        return urgence_telephone


class LoginForm(AuthenticationForm):
    """Formulaire de connexion qui affiche clairement que l'on peut saisir
    soit le nom d'utilisateur, soit l'adresse e-mail.
    """
    username = forms.CharField(
        label=_("Nom d'utilisateur ou email"),
        widget=forms.TextInput(attrs={'class': 'form-control', 'autofocus': True})
    )
    password = forms.CharField(
        label=_('Mot de passe'),
        strip=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )
