from django import forms
from django.forms import inlineformset_factory
from .models import Client, Facture, LigneFacture, Paiement


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['nom', 'email', 'telephone', 'adresse']


class FactureForm(forms.ModelForm):
    class Meta:
        model = Facture
        fields = ['client', 'date_emission', 'date_echeance', 'taux_tva', 'notes']
        widgets = {
            'date_emission': forms.DateInput(attrs={'type': 'date'}),
            'date_echeance': forms.DateInput(attrs={'type': 'date'}),
        }


class LigneFactureForm(forms.ModelForm):
    class Meta:
        model = LigneFacture
        fields = ['description', 'quantite', 'prix_unitaire']


LigneFormSet = inlineformset_factory(
    Facture, LigneFacture,
    form=LigneFactureForm,
    extra=3,
    can_delete=True,
    min_num=1,
    validate_min=True,
)


class PaiementForm(forms.ModelForm):
    class Meta:
        model = Paiement
        fields = ['montant', 'mode', 'date', 'reference']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }
