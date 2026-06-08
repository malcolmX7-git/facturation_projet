from django import forms
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from .models import CustomUser


class InscriptionForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ['email', 'nom', 'prenom', 'adresse', 'date_naissance', 'password1', 'password2']
        widgets = {
            'date_naissance': forms.DateInput(attrs={'type': 'date'}),
        }


class ProfilForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['nom', 'prenom', 'adresse', 'photo_profil']
