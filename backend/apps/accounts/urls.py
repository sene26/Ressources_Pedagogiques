from django.urls import path

from . import views, views_comptes

urlpatterns = [
    path("auth/connexion/", views.ConnexionView.as_view(), name="connexion"),
    path("auth/second-facteur/", views.SecondFacteurView.as_view(), name="second-facteur"),
    path("auth/second-facteur/activation/", views.ActivationSecondFacteurView.as_view(), name="activation-2fa"),
    path("auth/second-facteur/confirmation/", views.ConfirmationSecondFacteurView.as_view(), name="confirmation-2fa"),
    path("auth/rafraichir/", views.RafraichissementView.as_view(), name="rafraichir"),
    path("auth/deconnexion/", views.DeconnexionView.as_view(), name="deconnexion"),
    path("auth/mot-de-passe/oubli/", views.MotDePasseOubliView.as_view(), name="mot-de-passe-oubli"),
    path("auth/mot-de-passe/reinitialiser/", views.ReinitialisationView.as_view(), name="mot-de-passe-reinitialiser"),
    path("moi/", views.MoiView.as_view(), name="moi"),
    path("comptes/", views_comptes.ComptesView.as_view(), name="comptes"),
    path("comptes/import/", views_comptes.ImportComptesView.as_view(), name="comptes-import"),
    path("comptes/<uuid:uuid>/", views_comptes.CompteDetailView.as_view(), name="compte-detail"),
    path("comptes/<uuid:uuid>/roles/", views_comptes.RolesCompteView.as_view(), name="compte-roles"),
    path("comptes/<uuid:uuid>/second-facteur/reinitialiser/", views_comptes.ReinitialiserSecondFacteurView.as_view(),
         name="compte-reinitialiser-2fa"),
    path("comptes/<uuid:uuid>/activation/", views_comptes.RenvoyerActivationView.as_view(), name="compte-activation"),
    path("roles/", views_comptes.RolesView.as_view(), name="roles"),
]
