import uuid

from django.db import models


class ActifManager(models.Manager):
    """Ne retourne que les enregistrements non supprimés logiquement."""

    def get_queryset(self):
        return super().get_queryset().filter(est_actif=True)


class BaseModel(models.Model):
    """Champs communs à toutes les entités du domaine (DTS section 5.1/5.3)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    est_actif = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = ActifManager()
    tous_les_objets = models.Manager()

    class Meta:
        abstract = True

    def supprimer(self):
        """Suppression logique — préserve les FK et l'historique."""
        self.est_actif = False
        self.save(update_fields=["est_actif", "updated_at"])
