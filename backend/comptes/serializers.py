from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.exceptions import InvalidToken
from rest_framework_simplejwt.serializers import TokenRefreshSerializer

Utilisateur = get_user_model()


class InscriptionSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = Utilisateur
        fields = ("id", "email", "password")
        read_only_fields = ("id",)

    def create(self, validated_data):
        return Utilisateur.objects.create_user(**validated_data)


class RafraichissementSerializer(TokenRefreshSerializer):
    """simplejwt suppose que l'utilisateur du token existe toujours et ne
    rattrape pas Utilisateur.DoesNotExist (ex : compte supprimé en base
    après émission du refresh token) — on le convertit en 401 propre plutôt
    que de laisser planter la vue en 500."""

    def validate(self, attrs):
        try:
            return super().validate(attrs)
        except Utilisateur.DoesNotExist:
            raise InvalidToken("Token invalide ou utilisateur introuvable.")
