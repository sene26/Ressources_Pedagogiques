from rest_framework import serializers

from .models import AppartenanceEtablissement, Utilisateur


class ConnexionSerializer(serializers.Serializer):
    identifiant = serializers.CharField(max_length=254)
    mot_de_passe = serializers.CharField(max_length=256, trim_whitespace=False, write_only=True)


class AppartenanceSerializer(serializers.ModelSerializer):
    uuid = serializers.UUIDField(source="etablissement.uuid", read_only=True)
    nom = serializers.CharField(source="etablissement.nom", read_only=True)
    sigle = serializers.CharField(source="etablissement.sigle", read_only=True)
    roles = serializers.SerializerMethodField()

    class Meta:
        model = AppartenanceEtablissement
        fields = ["uuid", "nom", "sigle", "statut", "roles"]

    def get_roles(self, obj) -> list[str]:
        utilisateur = obj.utilisateur
        return sorted(code for code, etab in utilisateur._roles_actifs() if etab == obj.etablissement_id)


class MoiSerializer(serializers.ModelSerializer):
    etablissements = serializers.SerializerMethodField()
    est_admin_plateforme = serializers.BooleanField(read_only=True)

    class Meta:
        model = Utilisateur
        fields = ["uuid", "identifiant", "email", "telephone", "nom", "prenoms", "langue",
                  "est_admin_plateforme", "totp_actif", "etablissements"]

    def get_etablissements(self, obj):
        appartenances = obj.appartenances.filter(statut="ACTIVE", etablissement__actif=True).select_related(
            "etablissement", "utilisateur"
        )
        for a in appartenances:
            a.utilisateur = obj  # réutilise le cache des rôles de l'instance
        return AppartenanceSerializer(appartenances, many=True).data
