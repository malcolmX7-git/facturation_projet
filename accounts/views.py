from django.shortcuts import render, redirect
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.decorators import login_required
from .forms import InscriptionForm, ProfilForm


def inscription(request):
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Affectation du rôle par défaut (Comptable)
            from django.contrib.auth.models import Group
            groupe, _ = Group.objects.get_or_create(name='Comptable')
            user.groups.add(groupe)
            login(request, user)
            return redirect('/')
    else:
        form = InscriptionForm()
    return render(request, 'accounts/inscription.html', {'form': form})


@login_required
def profil(request):
    if request.method == 'POST':
        form = ProfilForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('profil')
    else:
        form = ProfilForm(instance=request.user)
    return render(request, 'accounts/profil.html', {'form': form})


@login_required
def changer_mot_de_passe(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            return redirect('profil')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'accounts/changer_mdp.html', {'form': form})
