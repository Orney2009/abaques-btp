from django.db import models

from catalogue.models import Abaque
from core.models import BaseModel


class AbaqueDonnee(BaseModel):
    """Valeurs de référence d'un abaque (DTS section 5.2/5.1).

    Structure libre par abaque (classe de béton, profilé acier, point d'une
    courbe...) : pas de schéma JSON fixe, un simple JSONField suffit — un
    schéma django-jsonform unique ne peut pas convenir à la fois à des
    caractéristiques béton, des géométries de profilés et des points de
    courbe, qui n'ont aucune structure commune.
    """

    abaque = models.ForeignKey(Abaque, on_delete=models.CASCADE, related_name="donnees")
    cle = models.CharField(max_length=100)
    valeurs = models.JSONField()
    ordre = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["ordre", "cle"]

    def __str__(self):
        return f"{self.abaque.nom} — {self.cle}"
