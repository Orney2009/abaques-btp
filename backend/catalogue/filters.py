import django_filters

from .models import Abaque


class AbaqueFilter(django_filters.FilterSet):
    """?q= et ?categorie= sur /abaques/ (DTS section 6.2)."""

    q = django_filters.CharFilter(field_name="nom", lookup_expr="icontains")
    categorie = django_filters.CharFilter(field_name="categorie__slug", lookup_expr="exact")

    class Meta:
        model = Abaque
        fields = ["q", "categorie"]
