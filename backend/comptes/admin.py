from django.contrib import admin
from django.contrib.auth.forms import BaseUserCreationForm, UserChangeForm

from .models import Utilisateur


class UtilisateurCreationForm(BaseUserCreationForm):
    class Meta(BaseUserCreationForm.Meta):
        model = Utilisateur
        fields = ("email", "role")


class UtilisateurChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = Utilisateur
        fields = ("email", "role", "est_actif")


@admin.register(Utilisateur)
class UtilisateurAdmin(admin.ModelAdmin):
    add_form = UtilisateurCreationForm
    form = UtilisateurChangeForm
    model = Utilisateur

    list_display = ("email", "role", "est_actif", "created_at")
    list_filter = ("role", "est_actif")
    search_fields = ("email",)
    ordering = ("email",)
    readonly_fields = ("id", "created_at", "updated_at", "last_login")

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Rôle et statut", {"fields": ("role", "est_actif")}),
        ("Métadonnées", {"fields": ("id", "created_at", "updated_at", "last_login")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("email", "role", "password1", "password2")}),
    )
