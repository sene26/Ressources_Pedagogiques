from django.urls import path
from rest_framework.routers import SimpleRouter

from . import views

routeur = SimpleRouter()
routeur.register("referentiels/pays", views.PaysViewSet, basename="pays")
routeur.register("referentiels/regions", views.RegionViewSet, basename="region")
routeur.register("referentiels/types-etablissement", views.TypeEtablissementViewSet, basename="type-etablissement")
routeur.register("etablissements", views.EtablissementViewSet, basename="etablissement")

urlpatterns = routeur.urls + [
    path("parametres/", views.ParametresView.as_view(), name="parametres"),
    path("parametres/<str:cle>/", views.ParametreDetailView.as_view(), name="parametre-detail"),
]
