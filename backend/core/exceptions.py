from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.http import Http404
from rest_framework import exceptions
from rest_framework.views import exception_handler

CODE_VALIDATION = "validation_error"
MESSAGE_VALIDATION = "Les données envoyées sont invalides."


def gestionnaire_exceptions(exc, context):
    """EXCEPTION_HANDLER DRF : met toute erreur gérée par DRF dans l'enveloppe
    de la DTS §6.1, { "error": { "code", "message", "details" } }.

    Les erreurs non gérées (500) restent à Django, et donc à Sentry.
    """
    response = exception_handler(exc, context)
    if response is None:
        return None
    response.data = {"error": _enveloppe(_equivalent_drf(exc), response.data)}
    return response


def _equivalent_drf(exc):
    # exception_handler traduit déjà ces exceptions Django en réponse,
    # mais garde l'exception d'origine, qui n'a pas de default_code.
    if isinstance(exc, Http404):
        return exceptions.NotFound()
    if isinstance(exc, DjangoPermissionDenied):
        return exceptions.PermissionDenied()
    return exc


def _enveloppe(exc, donnees):
    if isinstance(exc, exceptions.ValidationError):
        if isinstance(donnees, dict):
            return {"code": CODE_VALIDATION, "message": MESSAGE_VALIDATION, "details": donnees}
        if donnees and all(isinstance(message, str) and message for message in donnees):
            return {"code": CODE_VALIDATION, "message": " ".join(donnees), "details": {}}
        # Liste vide, ou une erreur par objet (serializer many=True) : pas de
        # message lisible à en tirer, la liste brute part dans details.
        details = {"non_field_errors": donnees} if donnees else {}
        return {"code": CODE_VALIDATION, "message": MESSAGE_VALIDATION, "details": details}

    if not isinstance(donnees, dict):
        donnees = {"detail": donnees}
    # simplejwt ajoute "code" et "messages" à "detail" : "code" fait doublon
    # avec celui de l'enveloppe, le reste part dans details.
    details = {cle: valeur for cle, valeur in donnees.items() if cle not in ("detail", "code")}
    return {
        "code": exc.default_code,
        "message": str(donnees.get("detail", exc.default_detail)),
        "details": details,
    }
