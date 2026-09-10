from rest_framework import generics, permissions
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .serializers import InscriptionSerializer, RafraichissementSerializer


class InscriptionView(generics.CreateAPIView):
    """POST /auth/register/ — création de compte (DTS section 6.3)."""

    permission_classes = (permissions.AllowAny,)
    serializer_class = InscriptionSerializer


class ConnexionView(TokenObtainPairView):
    """POST /auth/token/ — throttlée pour limiter le brute-force (DTS section 6.1)."""

    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "auth-token"


class RafraichissementView(TokenRefreshView):
    """POST /auth/token/refresh/ — cf. RafraichissementSerializer."""

    serializer_class = RafraichissementSerializer
