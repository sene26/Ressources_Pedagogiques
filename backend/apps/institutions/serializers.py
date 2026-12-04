from rest_framework import serializers

from . import parametres
from .models import Etablissement, Pays, Region, TypeEtablissement


class PaysSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pays
        fields = ["id", "code_iso", "nom", "devise", "langue_defaut"]


class RegionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Region
        fields = ["id", "pays", "code", "nom"]


class TypeEtablissementSerializer(serializers.ModelSerializer):
    class Meta:
        model = TypeEtablissement
        fields = ["id", "code", "libelle", "ordre_enseignement"]


class EtablissementSerializer(serializers.ModelSerializer):
    type_etablissement = serializers.SlugRelatedField(slug_field="code", queryset=TypeEtablissement.objects.all())
    region = serializers.PrimaryKeyRelatedField(queryset=Region.objects.all())
    region_nom = serializers.CharField(source="region.nom", read_only=True)

    class Meta:
        model = Etablissement
        fields = [
            "uuid", "nom", "sigle", "code_officiel", "type_etablissement", "region", "region_nom",
            "langue_defaut", "fuseau_horaire", "devise", "theme", "actif", "cree_le",
        ]
        read_only_fields = ["uuid", "cree_le"]

    def validate_devise(self, valeur):
        if len(valeur) != 3 or not valeur.isalpha():
            raise serializers.ValidationError("Code devise ISO 4217 attendu (ex. XOF).")
        return valeur.upper()


class ParametreSerializer(serializers.Serializer):
    cle = serializers.CharField(read_only=True)
    libelle = serializers.CharField(read_only=True)
    valeur = serializers.JSONField(allow_null=True)
    defaut = serializers.JSONField(read_only=True)
    personnalise = serializers.BooleanField(read_only=True)

    def validate(self, attrs):
        cle = self.context["cle"]
        try:
            attrs["valeur"] = parametres.valider(cle, attrs.get("valeur"))
        except parametres.ParametreInvalide as exc:
            raise serializers.ValidationError({"valeur": str(exc)}) from exc
        return attrs
