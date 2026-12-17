from django.shortcuts import get_object_or_404
from rest_framework import generics, mixins, permissions, status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import APIView

from catalogue.models import Abaque
from comptes.permissions import EstAdminOuLectureSeule

from .formules import ValeurHorsPlage, executer
from .models import AbaqueDonnee
from .serializers import AbaqueDonneeSerializer
from .signals import calcul_effectue


class AbaqueVisibleMixin:
    """404 si l'abaque de l'URL est inconnu ou masqué (est_actif=False, AB-009)."""

    def get_abaque(self):
        return get_object_or_404(Abaque, slug=self.kwargs["slug"])

    def get_queryset(self):
        return AbaqueDonnee.objects.filter(abaque=self.get_abaque())


class AbaqueDonneeListCreateView(AbaqueVisibleMixin, generics.ListCreateAPIView):
    """Valeurs de référence d'un abaque visible ; 404 si l'abaque est inconnu ou masqué."""

    serializer_class = AbaqueDonneeSerializer
    permission_classes = (EstAdminOuLectureSeule,)

    def perform_create(self, serializer):
        serializer.save(abaque=self.get_abaque())


class AbaqueDonneeDetailView(
    AbaqueVisibleMixin, mixins.UpdateModelMixin, mixins.DestroyModelMixin, generics.GenericAPIView
):
    """Pas de retrieve/PUT isolé : DTS section 6.2 ne liste que
    POST (sur la liste)/PATCH/DELETE pour gérer les valeurs de référence."""

    serializer_class = AbaqueDonneeSerializer
    permission_classes = (EstAdminOuLectureSeule,)
    lookup_url_kwarg = "donnee_id"
    http_method_names = ["patch", "delete", "options"]

    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)

    def delete(self, request, *args, **kwargs):
        return self.destroy(request, *args, **kwargs)

    def perform_destroy(self, instance):
        instance.supprimer()


class CalculImpossible(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_code = "calcul_impossible"
    default_detail = "Le calcul est impossible avec ces paramètres."


class CalculerView(APIView):
    """POST /abaques/{slug}/calculer/ — DTS section 6.2.

    Émet calcul_effectue après un calcul réussi ; c'est historique (L04)
    qui écoute ce signal pour journaliser la consultation, pas cette vue
    qui connaît historique (DTS/architecture — calcul ne dépend jamais de
    historique).
    """

    permission_classes = (permissions.AllowAny,)

    def post(self, request, slug):
        abaque = get_object_or_404(Abaque, slug=slug)
        try:
            resultat = executer(abaque, request.data)
        except ValeurHorsPlage as erreur:
            raise CalculImpossible(str(erreur)) from erreur

        utilisateur = request.user if request.user.is_authenticated else None
        calcul_effectue.send(sender=self.__class__, abaque=abaque, utilisateur=utilisateur)

        return Response(resultat)
