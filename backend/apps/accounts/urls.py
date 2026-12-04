from django.urls import path

from . import views

urlpatterns = [
    path("auth/connexion/", views.ConnexionView.as_view(), name="connexion"),
    path("auth/rafraichir/", views.RafraichissementView.as_view(), name="rafraichir"),
    path("auth/deconnexion/", views.DeconnexionView.as_view(), name="deconnexion"),
    path("moi/", views.MoiView.as_view(), name="moi"),
]
