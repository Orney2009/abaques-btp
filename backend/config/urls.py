"""URL configuration — voir DTS section 6 pour la liste complète des endpoints.

Les routes par ressource (categories, abaques, historique, signalements,
auth) sont ajoutées lot par lot (L01-L05) ; ce fichier ne porte pour
l'instant que l'admin, le préfixe /api/v1/ commun et un endpoint de santé
utilisé pour vérifier le déploiement.
"""

from django.contrib import admin
from django.http import JsonResponse
from django.urls import path


def health(request):
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/health/", health, name="health"),
    # api/v1/auth/, api/v1/categories/, api/v1/abaques/, api/v1/historique/,
    # api/v1/signalements/ : ajoutés lot par lot (L01-L05).
]
