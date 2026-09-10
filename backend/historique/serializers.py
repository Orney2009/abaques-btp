from rest_framework import serializers

from catalogue.models import Abaque

from .models import HistoriqueConsultation


class AbaqueResumeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Abaque
        fields = ["nom", "slug"]


class HistoriqueConsultationSerializer(serializers.ModelSerializer):
    abaque = AbaqueResumeSerializer(read_only=True)

    class Meta:
        model = HistoriqueConsultation
        fields = ["id", "abaque", "consulte_le"]
        read_only_fields = fields
