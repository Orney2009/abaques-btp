"""URL configuration — voir DTS section 6 pour la liste complète des endpoints.

Les routes par ressource (categories, abaques, historique, signalements)
sont ajoutées lot par lot (L02-L05) ; ce fichier porte l'admin, le préfixe
/api/v1/ commun, l'endpoint de santé utilisé pour vérifier le déploiement,
et /api/v1/auth/ (L01).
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
    # api/v1/categories/, api/v1/abaques/, api/v1/historique/,
    # api/v1/signalements/ : ajoutés lot par lot (L02-L05).
]
