from django.contrib import admin
from .models import Client, Facture, LigneFacture, Paiement


class LigneFactureInline(admin.TabularInline):
    model = LigneFacture
    extra = 1


class PaiementInline(admin.TabularInline):
    model = Paiement
    extra = 0


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['nom', 'email', 'telephone']
    search_fields = ['nom', 'email']


@admin.register(Facture)
class FactureAdmin(admin.ModelAdmin):
    list_display = ['numero', 'client', 'date_emission', 'date_echeance', 'statut']
    list_filter = ['statut']
    inlines = [LigneFactureInline, PaiementInline]


@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = ['facture', 'montant', 'mode', 'date']
