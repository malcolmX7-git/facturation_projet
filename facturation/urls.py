from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),

    # Clients
    path('clients/', views.ClientListView.as_view(), name='client_list'),
    path('clients/nouveau/', views.ClientCreateView.as_view(), name='client_create'),
    path('clients/<int:pk>/modifier/', views.ClientUpdateView.as_view(), name='client_update'),
    path('clients/<int:pk>/supprimer/', views.ClientDeleteView.as_view(), name='client_delete'),

    # Factures
    path('factures/', views.FactureListView.as_view(), name='facture_list'),
    path('factures/nouvelle/', views.facture_create, name='facture_create'),
    path('factures/<int:pk>/', views.FactureDetailView.as_view(), name='facture_detail'),
    path('factures/<int:pk>/modifier/', views.facture_update, name='facture_update'),
    path('factures/<int:pk>/pdf/', views.facture_pdf, name='facture_pdf'),

    # Paiements
    path('factures/<int:facture_pk>/paiement/', views.paiement_create, name='paiement_create'),
]
