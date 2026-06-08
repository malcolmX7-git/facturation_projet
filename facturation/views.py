from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.http import HttpResponse
from django.template.loader import render_to_string
from io import BytesIO

from .models import Client, Facture, Paiement
from .forms import ClientForm, FactureForm, LigneFormSet, PaiementForm


# ─── TABLEAU DE BORD ─────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    context = {
        'total_factures': Facture.objects.count(),
        'factures_payees': Facture.objects.filter(statut='payee').count(),
        'factures_retard': Facture.objects.filter(statut='retard').count(),
        'dernieres_factures': Facture.objects.select_related('client')[:5],
    }
    return render(request, 'facturation/dashboard.html', context)


# ─── CLIENTS ──────────────────────────────────────────────────────────────────

class ClientListView(LoginRequiredMixin, ListView):
    model = Client
    template_name = 'facturation/client_list.html'
    context_object_name = 'clients'
    paginate_by = 10


class ClientCreateView(LoginRequiredMixin, CreateView):
    model = Client
    form_class = ClientForm
    template_name = 'facturation/client_form.html'
    success_url = reverse_lazy('client_list')

    def form_valid(self, form):
        form.instance.cree_par = self.request.user
        return super().form_valid(form)


class ClientUpdateView(LoginRequiredMixin, UpdateView):
    model = Client
    form_class = ClientForm
    template_name = 'facturation/client_form.html'
    success_url = reverse_lazy('client_list')


class ClientDeleteView(LoginRequiredMixin, DeleteView):
    model = Client
    template_name = 'facturation/client_confirm_delete.html'
    success_url = reverse_lazy('client_list')


# ─── FACTURES ─────────────────────────────────────────────────────────────────

class FactureListView(LoginRequiredMixin, ListView):
    model = Facture
    template_name = 'facturation/facture_list.html'
    context_object_name = 'factures'
    paginate_by = 10

    def get_queryset(self):
        qs = super().get_queryset().select_related('client')
        statut = self.request.GET.get('statut')
        if statut:
            qs = qs.filter(statut=statut)
        return qs


class FactureDetailView(LoginRequiredMixin, DetailView):
    model = Facture
    template_name = 'facturation/facture_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['paiement_form'] = PaiementForm()
        return ctx


@login_required
def facture_create(request):
    if request.method == 'POST':
        form = FactureForm(request.POST)
        formset = LigneFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            facture = form.save(commit=False)
            facture.cree_par = request.user
            facture.save()
            formset.instance = facture
            formset.save()
            return redirect('facture_detail', pk=facture.pk)
    else:
        form = FactureForm()
        formset = LigneFormSet()
    return render(request, 'facturation/facture_form.html', {'form': form, 'formset': formset})


@login_required
def facture_update(request, pk):
    facture = get_object_or_404(Facture, pk=pk)
    if request.method == 'POST':
        form = FactureForm(request.POST, instance=facture)
        formset = LigneFormSet(request.POST, instance=facture)
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            return redirect('facture_detail', pk=pk)
    else:
        form = FactureForm(instance=facture)
        formset = LigneFormSet(instance=facture)
    return render(request, 'facturation/facture_form.html', {'form': form, 'formset': formset, 'facture': facture})


# ─── PAIEMENTS ────────────────────────────────────────────────────────────────

@login_required
def paiement_create(request, facture_pk):
    facture = get_object_or_404(Facture, pk=facture_pk)
    if request.method == 'POST':
        form = PaiementForm(request.POST)
        if form.is_valid():
            paiement = form.save(commit=False)
            paiement.facture = facture
            paiement.save()
            return redirect('facture_detail', pk=facture_pk)
    return redirect('facture_detail', pk=facture_pk)


# ─── PDF ──────────────────────────────────────────────────────────────────────

@login_required
def facture_pdf(request, pk):
    facture = get_object_or_404(Facture, pk=pk)
    html = render_to_string('facturation/facture_pdf.html', {'facture': facture})

    try:
        from xhtml2pdf import pisa
        buffer = BytesIO()
        pisa.CreatePDF(html, dest=buffer)
        pdf = buffer.getvalue()
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="facture_{facture.numero}.pdf"'
        return response
    except ImportError:
        return HttpResponse("xhtml2pdf non installé. Lancez: pip install xhtml2pdf", status=500)
