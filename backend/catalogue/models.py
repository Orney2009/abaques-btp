from django.db import models

from core.models import BaseModel

from .recherche import CHAMPS_RECHERCHABLES, texte_recherche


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
    recherche = models.TextField(
        blank=True,
        editable=False,
        help_text="Nom et référence normative normalisés, sur lesquels porte ?q= (AB-005).",
    )

    class Meta:
        ordering = ["nom"]

    def __str__(self):
        return self.nom

    def save(self, *args, **kwargs):
        # Dérivé en Python plutôt que par unaccent : SQLite (tests) et PostgreSQL
        # (prod) cherchent alors de la même façon. queryset.update() et bulk_*
        # contournent save() et laisseraient ce champ périmé.
        update_fields = kwargs.get("update_fields")
        if update_fields is None:
            self.recherche = texte_recherche(self)
        elif set(CHAMPS_RECHERCHABLES) & set(update_fields):
            self.recherche = texte_recherche(self)
            kwargs["update_fields"] = {*update_fields, "recherche"}
        super().save(*args, **kwargs)
