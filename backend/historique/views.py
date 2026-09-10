from rest_framework import generics, mixins, permissions
from rest_framework.pagination import PageNumberPagination

from .models import HistoriqueConsultation
from .serializers import HistoriqueConsultationSerializer


class HistoriquePagination(PageNumberPagination):
    """Seule ressource paginée de l'API (DTS section 6.1)."""

    page_size = 20
    page_size_query_param = "page_size"


class HistoriqueListView(generics.ListAPIView):
    serializer_class = HistoriqueConsultationSerializer
    permission_classes = (permissions.IsAuthenticated,)
    pagination_class = HistoriquePagination

    def get_queryset(self):
        return HistoriqueConsultation.objects.filter(utilisateur=self.request.user).select_related("abaque")


class HistoriqueDetailView(mixins.DestroyModelMixin, generics.GenericAPIView):
    """Pas de retrieve/PATCH : DTS section 6.2 ne liste que DELETE sur /historique/{id}/."""

    serializer_class = HistoriqueConsultationSerializer
    permission_classes = (permissions.IsAuthenticated,)
    http_method_names = ["delete", "options"]

    def get_queryset(self):
        return HistoriqueConsultation.objects.filter(utilisateur=self.request.user)

    def delete(self, request, *args, **kwargs):
        return self.destroy(request, *args, **kwargs)

    def perform_destroy(self, instance):
        instance.supprimer()
