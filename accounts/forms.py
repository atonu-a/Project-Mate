from django import forms
from django.conf import settings
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.forms import PasswordResetForm as DjangoPasswordResetForm
from django.contrib.auth.models import User


class PasswordResetForm(DjangoPasswordResetForm):
    def save(self, *args, domain_override=None, **kwargs):
        if domain_override is None:
            domain_override = getattr(settings, "SITE_DOMAIN", None)
        return super().save(*args, domain_override=domain_override, **kwargs)

class RegistrationForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Jordan'})
    )
    last_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Lee'})
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'placeholder': 'you@example.com'})
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field_name, field in self.fields.items():
            current_class = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = f"{current_class} form-input".strip()

        self.fields['username'].widget.attrs.update({'placeholder': 'jordan_lee'})
        self.fields['first_name'].widget.attrs.update({'placeholder': 'Jordan'})
        self.fields['last_name'].widget.attrs.update({'placeholder': 'Lee'})
        self.fields['email'].widget.attrs.update({'placeholder': 'you@example.com'})
        
        if 'password1' in self.fields:
            self.fields['password1'].widget.attrs.update({'placeholder': 'At least 8 characters'})
        if 'password2' in self.fields:
            self.fields['password2'].widget.attrs.update({'placeholder': 'Re-enter password'})
            
            
# ===========================
# Continue with Google
# ===========================

class GoogleSignupForm(forms.Form):
    first_name = forms.CharField(
        max_length=150,
        required=True,
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
    )
    username = forms.CharField(
        max_length=150,
        required=True,
    )
    email = forms.EmailField(
        required=True,
        disabled=True,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-input'

    def clean_username(self):
        username = self.cleaned_data['username']

        if User.objects.filter(username=username).exists():
            raise forms.ValidationError(
                "This username is already taken."
            )

        return username