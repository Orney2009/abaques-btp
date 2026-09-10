from rest_framework import generics, mixins

from comptes.permissions import EstAdminOuLectureSeule

from .filters import AbaqueFilter
from .models import Abaque, Categorie
from .serializers import AbaqueSerializer, CategorieSerializer


class CategorieListCreateView(generics.ListCreateAPIView):
    queryset = Categorie.objects.all()
    serializer_class = CategorieSerializer
    permission_classes = (EstAdminOuLectureSeule,)
    filter_backends = ()


class CategorieDetailView(mixins.UpdateModelMixin, mixins.DestroyModelMixin, generics.GenericAPIView):
    """Pas de retrieve : DTS section 6.2 ne liste que PATCH/DELETE sur /categories/{slug}/."""

    queryset = Categorie.objects.all()
    serializer_class = CategorieSerializer
    permission_classes = (EstAdminOuLectureSeule,)
    lookup_field = "slug"
    http_method_names = ["patch", "delete", "options"]

    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)

    def delete(self, request, *args, **kwargs):
        return self.destroy(request, *args, **kwargs)

    def perform_destroy(self, instance):
        instance.supprimer()


class AbaqueListCreateView(generics.ListCreateAPIView):
    queryset = Abaque.objects.select_related("categorie").all()
    serializer_class = AbaqueSerializer
    permission_classes = (EstAdminOuLectureSeule,)
    filterset_class = AbaqueFilter


class AbaqueDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Pas de PUT : DTS section 6.2 ne liste que PATCH sur /abaques/{slug}/."""

    queryset = Abaque.objects.select_related("categorie").all()
    serializer_class = AbaqueSerializer
    permission_classes = (EstAdminOuLectureSeule,)
    lookup_field = "slug"
    http_method_names = ["get", "patch", "delete", "options"]

    def perform_destroy(self, instance):
        instance.supprimer()
