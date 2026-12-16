"""URL configuration — voir DTS section 6 pour la liste complète des endpoints.

Ce fichier porte l'admin, le préfixe /api/v1/ commun, l'endpoint de santé
utilisé pour vérifier le déploiement, /api/v1/auth/ (L01),
categories/abaques (L02), donnees/calculer (L03), historique (L04) et
signalements (L05) — tous les lots MVP sont maintenant routés.
"""

from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def health(request):
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/health/", health, name="health"),
    path("api/v1/auth/", include("comptes.urls")),
    path("api/v1/", include("catalogue.urls")),
    path("api/v1/", include("calcul.urls")),
    path("api/v1/", include("historique.urls")),
    path("api/v1/", include("signalements.urls")),
]

# Actifs seulement avec DEBUG=False : en développement, Django affiche sa
# page de débogage à la place.
handler404 = "core.views.page_introuvable"
handler400 = "core.views.requete_invalide"
