from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

Utilisateur = get_user_model()


class InscriptionSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = Utilisateur
        fields = ("id", "email", "password")
        read_only_fields = ("id",)

    def create(self, validated_data):
        return Utilisateur.objects.create_user(**validated_data)
