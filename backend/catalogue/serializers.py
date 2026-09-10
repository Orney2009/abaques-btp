from rest_framework import serializers

from .models import Abaque, Categorie


class CategorieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categorie
        fields = ["id", "nom", "slug", "ordre_affichage"]
        read_only_fields = ["id"]


class AbaqueSerializer(serializers.ModelSerializer):
    categorie = serializers.SlugRelatedField(slug_field="slug", queryset=Categorie.objects.all())
    categorie_nom = serializers.CharField(source="categorie.nom", read_only=True)

    class Meta:
        model = Abaque
        fields = [
            "id",
            "categorie",
            "categorie_nom",
            "nom",
            "slug",
            "description",
            "type_interaction",
            "reference_normative",
            "slug_calcul",
        ]
        read_only_fields = ["id"]
