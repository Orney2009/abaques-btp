from rest_framework import generics, mixins, permissions

from comptes.permissions import EstAdmin

from .models import SignalementAbaque
from .serializers import SignalementCreationSerializer, SignalementSerializer


class SignalementListCreateView(generics.ListCreateAPIView):
    """POST public (DTS 4.3 — signalement possible sans compte) ; GET admin."""

    queryset = SignalementAbaque.objects.all()

    def get_serializer_class(self):
        return SignalementCreationSerializer if self.request.method == "POST" else SignalementSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [permissions.AllowAny()]
        return [EstAdmin()]


class SignalementDetailView(mixins.UpdateModelMixin, generics.GenericAPIView):
    """Pas de GET/DELETE isolé : DTS section 6.2 ne liste que PATCH (changer le statut)."""

    queryset = SignalementAbaque.objects.all()
    serializer_class = SignalementSerializer
    permission_classes = (EstAdmin,)
    http_method_names = ["patch", "options"]

    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)
