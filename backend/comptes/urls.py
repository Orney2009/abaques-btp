from django.urls import path

from .views import ConnexionView, InscriptionView, RafraichissementView

urlpatterns = [
    path("register/", InscriptionView.as_view(), name="auth-register"),
    path("token/", ConnexionView.as_view(), name="token-obtain-pair"),
    path("token/refresh/", RafraichissementView.as_view(), name="token-refresh"),
]
