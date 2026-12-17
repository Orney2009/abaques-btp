import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone

from catalogue.models import Abaque
from core.models import ActifManager


class HistoriqueConsultation(models.Model):
    """Abaques récemment consultés par un utilisateur connecté (DTS section
    5.2). Une seule entrée par couple (utilisateur, abaque) : chaque calcul
    remet consulte_le à l'heure courante (AB-007). Pas de updated_at,
    consulte_le en tient lieu."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="historique")
    abaque = models.ForeignKey(Abaque, on_delete=models.CASCADE, related_name="consultations")
    consulte_le = models.DateTimeField(default=timezone.now, editable=False)
    est_actif = models.BooleanField(default=True)

    objects = ActifManager()
    tous_les_objets = models.Manager()

    class Meta:
        ordering = ["-consulte_le"]
        # Porte aussi sur les entrées supprimées logiquement : un nouveau
        # calcul réactive l'entrée existante au lieu d'en créer une seconde.
        constraints = [
            models.UniqueConstraint(fields=["utilisateur", "abaque"], name="historique_unique_utilisateur_abaque"),
        ]

    def __str__(self):
        return f"{self.utilisateur} — {self.abaque} ({self.consulte_le:%Y-%m-%d %H:%M})"

    def supprimer(self):
        self.est_actif = False
        self.save(update_fields=["est_actif"])
