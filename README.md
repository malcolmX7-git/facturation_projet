# Facturation Django — Projet CCP ISEP 2026

Application de facturation et gestion de paiements pour TPE/auto-entrepreneur.

## Stack
- Django 4.2
- PostgreSQL
- Bootstrap 5 (CDN)
- xhtml2pdf (génération PDF)

## Installation

```bash
# 1. Cloner le dépôt
git clone <votre-repo>
cd facturation_project

# 2. Créer et activer l'environnement virtuel
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Configurer la base de données PostgreSQL
# Créer la base : facturation_db
# Modifier config/settings.py avec vos credentials

# 5. Appliquer les migrations
python manage.py makemigrations
python manage.py migrate

# 6. Créer les rôles système
python manage.py createsystemroles

# 7. Créer un superutilisateur
python manage.py createsuperuser

# 8. Lancer le serveur
python manage.py runserver
```

## Fonctionnalités

- Authentification complète (inscription, connexion, déconnexion, changement de mot de passe)
- Email comme identifiant principal
- Rôles : Comptable (accès complet) / Client (lecture seule)
- Gestion des clients (CRUD)
- Création de factures avec lignes d'articles et TVA
- Enregistrement des paiements
- Calcul automatique du statut (payée / partielle / en retard)
- Génération de PDF (xhtml2pdf)
- Pagination sur les listes
- Tableau de bord synthétique

## Structure

```
facturation_project/
├── config/          # Settings, URLs, WSGI
├── accounts/        # CustomUser, authentification
├── facturation/     # Modèles, vues, templates métier
│   └── management/commands/createsystemroles.py
├── templates/       # Templates HTML
├── requirements.txt
└── manage.py
```
