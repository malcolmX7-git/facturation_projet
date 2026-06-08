from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from facturation.models import Client, Facture, Paiement


class Command(BaseCommand):
    help = 'Crée les rôles système (Comptable, Client)'

    def handle(self, *args, **options):
        # Récupère toutes les permissions facturation
        modeles = [Client, Facture, Paiement]
        toutes_permissions = []
        for modele in modeles:
            ct = ContentType.objects.get_for_model(modele)
            toutes_permissions.extend(Permission.objects.filter(content_type=ct))

        # Rôle Comptable : accès complet
        comptable, created = Group.objects.get_or_create(name='Comptable')
        comptable.permissions.set(toutes_permissions)
        self.stdout.write(self.style.SUCCESS(
            f"{'Créé' if created else 'Mis à jour'}: Comptable ({len(toutes_permissions)} permissions)"
        ))

        # Rôle Client : lecture seule sur les factures
        ct_facture = ContentType.objects.get_for_model(Facture)
        perm_lecture = Permission.objects.filter(content_type=ct_facture, codename__startswith='view')
        client_groupe, created = Group.objects.get_or_create(name='Client')
        client_groupe.permissions.set(perm_lecture)
        self.stdout.write(self.style.SUCCESS(
            f"{'Créé' if created else 'Mis à jour'}: Client (lecture seule)"
        ))
