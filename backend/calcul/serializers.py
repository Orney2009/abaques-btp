from rest_framework import serializers

from .models import AbaqueDonnee


class AbaqueDonneeSerializer(serializers.ModelSerializer):
    class Meta:
        model = AbaqueDonnee
        fields = ["id", "cle", "valeurs", "ordre"]
        read_only_fields = ["id"]
