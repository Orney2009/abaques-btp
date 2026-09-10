from django.urls import path

from .views import AbaqueDonneeDetailView, AbaqueDonneeListCreateView, CalculerView

urlpatterns = [
    path("abaques/<slug:slug>/donnees/", AbaqueDonneeListCreateView.as_view(), name="abaque-donnee-list-create"),
    path(
        "abaques/<slug:slug>/donnees/<uuid:donnee_id>/",
        AbaqueDonneeDetailView.as_view(),
        name="abaque-donnee-detail",
    ),
    path("abaques/<slug:slug>/calculer/", CalculerView.as_view(), name="abaque-calculer"),
]
