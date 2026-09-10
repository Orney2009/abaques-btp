import uuid

from django.conf import settings
from django.db import models

from catalogue.models import Abaque
from core.models import ActifManager


class HistoriqueConsultation(models.Model):
    """Abaques récemment consultés par un utilisateur connecté (DTS section
    5.2). Champs volontairement plus restreints que core.BaseModel : pas
    de updated_at (une entrée d'historique n'est jamais modifiée, seulement
    créée ou supprimée), consulte_le en fait office de date de création."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="historique")
    abaque = models.ForeignKey(Abaque, on_delete=models.CASCADE, related_name="consultations")
    consulte_le = models.DateTimeField(auto_now_add=True)
    est_actif = models.BooleanField(default=True)

    objects = ActifManager()
    tous_les_objets = models.Manager()

    class Meta:
        ordering = ["-consulte_le"]

    def __str__(self):
        return f"{self.utilisateur} — {self.abaque} ({self.consulte_le:%Y-%m-%d %H:%M})"

    def supprimer(self):
        self.est_actif = False
        self.save(update_fields=["est_actif"])
