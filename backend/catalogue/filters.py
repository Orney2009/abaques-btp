import django_filters

from .models import Abaque
from .recherche import normaliser


class AbaqueFilter(django_filters.FilterSet):
    """?q= et ?categorie= sur /abaques/ (DTS section 6.2).

    q cherche dans le nom et la référence normative, sans tenir compte des accents ni de la casse (AB-005).
    Avec plusieurs mots, chacun doit apparaître, dans n'importe quel ordre (AB-006).
    """

    q = django_filters.CharFilter(method="filtrer_recherche")
    categorie = django_filters.CharFilter(field_name="categorie__slug", lookup_expr="exact")

    class Meta:
        model = Abaque
        fields = ["q", "categorie"]

    def filtrer_recherche(self, queryset, name, value):
        for mot in normaliser(value).split():
            queryset = queryset.filter(recherche__contains=mot)
        return queryset
