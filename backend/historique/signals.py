from django.dispatch import receiver

from calcul.signals import calcul_effectue

from .models import HistoriqueConsultation


@receiver(calcul_effectue)
def enregistrer_consultation(sender, abaque, utilisateur, **kwargs):
    if utilisateur is None:
        return
    HistoriqueConsultation.objects.create(utilisateur=utilisateur, abaque=abaque)
