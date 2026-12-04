from django.contrib import admin

from .models import Etablissement, Pays, Region, TypeEtablissement

admin.site.register(Pays)
admin.site.register(Region)
admin.site.register(TypeEtablissement)


@admin.register(Etablissement)
class EtablissementAdmin(admin.ModelAdmin):
    list_display = ["nom", "sigle", "type_etablissement", "region", "actif"]
    list_filter = ["type_etablissement", "region", "actif"]
    search_fields = ["nom", "sigle", "code_officiel"]
