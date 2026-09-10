from django.urls import path

from .views import AbaqueDetailView, AbaqueListCreateView, CategorieDetailView, CategorieListCreateView

urlpatterns = [
    path("categories/", CategorieListCreateView.as_view(), name="categorie-list-create"),
    path("categories/<slug:slug>/", CategorieDetailView.as_view(), name="categorie-detail"),
    path("abaques/", AbaqueListCreateView.as_view(), name="abaque-list-create"),
    path("abaques/<slug:slug>/", AbaqueDetailView.as_view(), name="abaque-detail"),
]
