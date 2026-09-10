from rest_framework import serializers

from .models import SignalementAbaque


class SignalementCreationSerializer(serializers.ModelSerializer):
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
