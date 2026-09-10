from rest_framework.permissions import SAFE_METHODS, BasePermission

from .models import Utilisateur


def _est_admin(user):
    return bool(user and user.is_authenticated and user.role == Utilisateur.Role.ADMIN)


class EstAdmin(BasePermission):
    """Autorise uniquement les comptes avec le rôle admin (DTS section 4.2)."""

    def has_permission(self, request, view):
        return _est_admin(request.user)


class EstAdminOuLectureSeule(BasePermission):
    """Lecture publique, écriture réservée au rôle admin (DTS section 6.2 — Categorie/Abaque)."""

    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or _est_admin(request.user)
