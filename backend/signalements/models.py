import uuid

from django.conf import settings
from django.db import models

from core.models import ActifManager


class SignalementAbaque(models.Model):
    """Signalement d'un abaque manquant (DTS section 5.2, US-09). Pas de FK
    vers Abaque : le signalement porte justement sur un abaque qui n'existe
    pas encore au catalogue. Schéma restreint comme HistoriqueConsultation
    (pas de updated_at — un signalement n'est modifié que via son statut,
    par l'admin)."""

    class Statut(models.TextChoices):
        NOUVEAU = "nouveau", "Nouveau"
        TRAITE = "traite", "Traité"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="signalements"
    )
    message = models.TextField()
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.NOUVEAU)
    est_actif = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ActifManager()
    tous_les_objets = models.Manager()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Signalement {self.statut} — {self.created_at:%Y-%m-%d}"

    def supprimer(self):
        self.est_actif = False
        self.save(update_fields=["est_actif"])
