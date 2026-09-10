from django.contrib import admin

from .models import AbaqueDonnee


@admin.register(AbaqueDonnee)
class AbaqueDonneeAdmin(admin.ModelAdmin):
    # Pas d'inline sur AbaqueAdmin (catalogue) : l'architecture retenue fait
    # dépendre calcul de catalogue, jamais l'inverse (Architecture_Decoupage
    # section 3) — un inline nécessiterait que catalogue/admin.py importe
    # depuis calcul, ce qui inverserait cette dépendance.
    list_display = ("abaque", "cle", "ordre", "est_actif")
    list_filter = ("abaque", "est_actif")
    search_fields = ("cle",)
    autocomplete_fields = ("abaque",)
    ordering = ("abaque", "ordre", "cle")

    def get_queryset(self, request):
        return self.model.tous_les_objets.all()
