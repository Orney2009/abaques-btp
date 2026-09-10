from django.urls import path

from .views import HistoriqueDetailView, HistoriqueListView

urlpatterns = [
    path("historique/", HistoriqueListView.as_view(), name="historique-list"),
    path("historique/<uuid:pk>/", HistoriqueDetailView.as_view(), name="historique-detail"),
]
