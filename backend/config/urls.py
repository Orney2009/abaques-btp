"""URL configuration — voir DTS section 6 pour la liste complète des endpoints.

Les routes par ressource sont ajoutées lot par lot ; ce fichier porte
l'admin, le préfixe /api/v1/ commun, l'endpoint de santé utilisé pour
vérifier le déploiement, /api/v1/auth/ (L01), categories/abaques (L02),
donnees/calculer (L03) et historique (L04). Reste : signalements (L05).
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
    # api/v1/signalements/ : ajouté en L05.
]
