from django.contrib import admin

from .models import SignalementAbaque


@admin.register(SignalementAbaque)
class SignalementAbaqueAdmin(admin.ModelAdmin):
    list_display = ("message_court", "statut", "utilisateur", "created_at", "est_actif")
    list_filter = ("statut", "est_actif")
    search_fields = ("message", "utilisateur__email")
    autocomplete_fields = ("utilisateur",)
    ordering = ("-created_at",)
    # message/utilisateur non modifiables : l'admin ne fait que traiter le
    # signalement (changer le statut), jamais réécrire ce qu'un étudiant a écrit.
    readonly_fields = ("id", "utilisateur", "message", "created_at")

    def get_queryset(self, request):
        return self.model.tous_les_objets.all()

    @admin.display(description="Message")
    def message_court(self, obj):
        return obj.message[:60] + ("…" if len(obj.message) > 60 else "")
