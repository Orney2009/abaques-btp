from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import ConnexionView, InscriptionView

urlpatterns = [
    path("register/", InscriptionView.as_view(), name="auth-register"),
    path("token/", ConnexionView.as_view(), name="token-obtain-pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
]
