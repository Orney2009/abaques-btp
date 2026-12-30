from django.http import JsonResponse
from django.views import defaults

PREFIXE_API = "/api/"


def _enveloppe(code, message, statut):
    return JsonResponse({"error": {"code": code, "message": message, "details": {}}}, status=statut)


def page_introuvable(request, exception):
    """handler404 : enveloppe de la DTS §6.1 sous /api/ (AB-002), page Django ailleurs (admin)."""
    if request.path_info.startswith(PREFIXE_API):
        return _enveloppe("not_found", "Cette adresse de l'API n'existe pas.", 404)
    return defaults.page_not_found(request, exception)


def requete_invalide(request, exception):
    """handler400 : enveloppe de la DTS §6.1 sous /api/ (AB-002), page Django ailleurs (admin)."""
    if request.path_info.startswith(PREFIXE_API):
        return _enveloppe("bad_request", "La requête est invalide.", 400)
    return defaults.bad_request(request, exception)
