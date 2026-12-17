from django.dispatch import receiver
from django.utils import timezone

from calcul.signals import calcul_effectue

from .models import HistoriqueConsultation


@receiver(calcul_effectue)
def enregistrer_consultation(sender, abaque, utilisateur, **kwargs):
    if utilisateur is None:
        return
    # tous_les_objets : l'entrée retirée par l'utilisateur existe encore
    # (suppression logique) et la contrainte d'unicité interdit d'en créer
    # une autre. update_or_create reste sûr face à deux calculs simultanés :
    # le perdant de la course à l'INSERT relit la ligne puis la met à jour.
    HistoriqueConsultation.tous_les_objets.update_or_create(
        utilisateur=utilisateur,
        abaque=abaque,
        defaults={"consulte_le": timezone.now(), "est_actif": True},
    )
