from rest_framework import serializers

from .models import SignalementAbaque

# Le POST est public : sans plafond, un envoi suffit à remplir la base (#31).
# Valeur reprise par le maxlength de SignalementForm.vue (AB-003).
LONGUEUR_MAX_MESSAGE = 2000


class SignalementCreationSerializer(serializers.ModelSerializer):
    message = serializers.CharField(max_length=LONGUEUR_MAX_MESSAGE)

    class Meta:
        model = SignalementAbaque
        fields = ["id", "message"]
        read_only_fields = ["id"]

    def create(self, validated_data):
        request = self.context["request"]
        utilisateur = request.user if request.user.is_authenticated else None
        return SignalementAbaque.objects.create(utilisateur=utilisateur, **validated_data)


class SignalementSerializer(serializers.ModelSerializer):
    utilisateur_email = serializers.SerializerMethodField()

    class Meta:
        model = SignalementAbaque
        fields = ["id", "utilisateur_email", "message", "statut", "created_at"]
        read_only_fields = ["id", "utilisateur_email", "message", "created_at"]

    def get_utilisateur_email(self, obj):
        return obj.utilisateur.email if obj.utilisateur else None
