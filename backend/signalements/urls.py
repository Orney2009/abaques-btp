from django.urls import path

from .views import SignalementDetailView, SignalementListCreateView

urlpatterns = [
    path("signalements/", SignalementListCreateView.as_view(), name="signalement-list-create"),
    path("signalements/<uuid:pk>/", SignalementDetailView.as_view(), name="signalement-detail"),
]
