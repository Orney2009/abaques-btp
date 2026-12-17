from django.contrib import admin

from .models import HistoriqueConsultation


@admin.register(HistoriqueConsultation)
class HistoriqueConsultationAdmin(admin.ModelAdmin):
    list_display = ("utilisateur", "abaque", "consulte_le", "est_actif")
    list_filter = ("est_actif",)
    search_fields = ("utilisateur__email", "abaque__nom")
    autocomplete_fields = ("utilisateur", "abaque")
    readonly_fields = ("consulte_le",)
    ordering = ("-consulte_le",)

    def get_queryset(self, request):
        return self.model.tous_les_objets.all()
