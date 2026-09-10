from django.contrib import admin

from .models import Abaque, Categorie


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ("nom", "slug", "ordre_affichage", "est_actif")
    list_filter = ("est_actif",)
    search_fields = ("nom",)
    prepopulated_fields = {"slug": ("nom",)}
    ordering = ("ordre_affichage", "nom")

    def get_queryset(self, request):
        # tous_les_objets (pas objects) : un admin doit pouvoir retrouver et
        # réactiver une catégorie supprimée logiquement (core.BaseModel).
        return self.model.tous_les_objets.all()


@admin.register(Abaque)
class AbaqueAdmin(admin.ModelAdmin):
    list_display = ("nom", "categorie", "type_interaction", "est_actif")
    list_filter = ("categorie", "type_interaction", "est_actif")
    search_fields = ("nom", "reference_normative")
    prepopulated_fields = {"slug": ("nom",)}
    ordering = ("nom",)

    def get_queryset(self, request):
        return self.model.tous_les_objets.all()
