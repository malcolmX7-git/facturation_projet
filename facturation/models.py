from django.db import models
from django.conf import settings
from django.utils import timezone
from decimal import Decimal


class Client(models.Model):
    nom = models.CharField(max_length=200)
    email = models.EmailField()
    telephone = models.CharField(max_length=20, blank=True)
    adresse = models.TextField(blank=True)
    cree_par = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return self.nom

    class Meta:
        ordering = ['nom']
        verbose_name = 'Client'


class Facture(models.Model):
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('partielle', 'Partiellement payée'),
        ('payee', 'Payée'),
        ('retard', 'En retard'),
    ]

    numero = models.CharField(max_length=20, unique=True, blank=True)
    client = models.ForeignKey(Client, on_delete=models.PROTECT, related_name='factures')
    date_emission = models.DateField(default=timezone.now)
    date_echeance = models.DateField()
    taux_tva = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('18.00'))
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    notes = models.TextField(blank=True)
    cree_par = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    def save(self, *args, **kwargs):
        if not self.numero:
            last = Facture.objects.order_by('-id').first()
            num = (last.id + 1) if last else 1
            self.numero = f"FAC-{num:04d}"
        super().save(*args, **kwargs)

    @property
    def sous_total(self):
        return sum(l.total_ht for l in self.lignes.all())

    @property
    def montant_tva(self):
        return self.sous_total * self.taux_tva / 100

    @property
    def total_ttc(self):
        return self.sous_total + self.montant_tva

    @property
    def total_paye(self):
        return sum(p.montant for p in self.paiements.all())

    @property
    def solde_du(self):
        return self.total_ttc - self.total_paye

    def mettre_a_jour_statut(self):
        solde = self.solde_du
        if solde <= 0:
            self.statut = 'payee'
        elif self.total_paye > 0:
            self.statut = 'partielle'
        elif self.date_echeance < timezone.now().date():
            self.statut = 'retard'
        else:
            self.statut = 'en_attente'
        self.save()

    def __str__(self):
        return f"{self.numero} – {self.client}"

    class Meta:
        ordering = ['-date_emission']


class LigneFacture(models.Model):
    facture = models.ForeignKey(Facture, on_delete=models.CASCADE, related_name='lignes')
    description = models.CharField(max_length=255)
    quantite = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    prix_unitaire = models.DecimalField(max_digits=12, decimal_places=2)

    @property
    def total_ht(self):
        return self.quantite * self.prix_unitaire

    def __str__(self):
        return f"{self.description} x{self.quantite}"


class Paiement(models.Model):
    MODE_CHOICES = [
        ('virement', 'Virement bancaire'),
        ('especes', 'Espèces'),
        ('cheque', 'Chèque'),
        ('mobile', 'Mobile Money'),
    ]

    facture = models.ForeignKey(Facture, on_delete=models.CASCADE, related_name='paiements')
    montant = models.DecimalField(max_digits=12, decimal_places=2)
    mode = models.CharField(max_length=20, choices=MODE_CHOICES)
    date = models.DateField(default=timezone.now)
    reference = models.CharField(max_length=100, blank=True)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.facture.mettre_a_jour_statut()

    def __str__(self):
        return f"{self.montant} FCFA – {self.facture.numero}"

    class Meta:
        ordering = ['-date']
