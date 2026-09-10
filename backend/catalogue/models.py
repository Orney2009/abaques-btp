from django.db import models

from core.models import BaseModel


class Categorie(BaseModel):
    nom = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    ordre_affichage = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["ordre_affichage", "nom"]

    def __str__(self):
        return self.nom


class Abaque(BaseModel):
    class TypeInteraction(models.TextChoices):
        INTERPOLATION = "interpolation", "Interpolation"
        VALEUR_DERIVEE = "valeur_derivee", "Valeur dérivée"
        OPTIMISEUR = "optimiseur", "Optimiseur"
        CONSULTATION = "consultation", "Consultation"

    categorie = models.ForeignKey(Categorie, on_delete=models.RESTRICT, related_name="abaques")
    nom = models.CharField(max_length=200, db_index=True)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    type_interaction = models.CharField(max_length=20, choices=TypeInteraction.choices)
    reference_normative = models.CharField(max_length=200, blank=True)
    slug_calcul = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        ordering = ["nom"]

    def __str__(self):
        return self.nom
