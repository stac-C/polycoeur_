from django import forms
from .models import Submission, Category, NewsletterSubscriber


class SubmissionForm(forms.ModelForm):
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        empty_label='Choisir une catégorie (facultatif)',
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Submission
        fields = ['title', 'description', 'image', 'category']

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if not image:
            raise forms.ValidationError('Une image est requise.')

        # Validate content type
        valid_mime_types = ['image/jpeg', 'image/png', 'image/webp']
        content_type = getattr(image, 'content_type', '')
        if content_type not in valid_mime_types:
            raise forms.ValidationError('Type d\'image non supporté. Utilisez JPEG, PNG ou WebP.')

        # Validate file size (<= 5MB)
        max_size = 5 * 1024 * 1024
        if image.size > max_size:
            raise forms.ValidationError('L\'image est trop lourde (max 5MB).')

        return image


class NewsletterSubscribeForm(forms.ModelForm):
    """Form for newsletter subscription with email and optional name."""
    class Meta:
        model = NewsletterSubscriber
        fields = ['email', 'name']
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'votre@email.com'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Votre nom (optionnel)'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        # Check if already subscribed
        if NewsletterSubscriber.objects.filter(email=email, is_active=True).exists():
            raise forms.ValidationError('Vous êtes déjà abonné à cette adresse e-mail.')
        return email
