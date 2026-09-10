from rest_framework.permissions import BasePermission

from .models import Utilisateur


class EstAdmin(BasePermission):
    """Autorise uniquement les comptes avec le rôle admin (DTS section 4.2)."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == Utilisateur.Role.ADMIN
        )
