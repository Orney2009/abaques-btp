# #43 : sans table Nγ, l'abaque terzaghi ne peut rien calculer. On le masque
# par suppression logique (est_actif) plutôt que de supprimer la fiche : un
# admin la réactive depuis l'admin Django une fois Nγ saisie, en réactivant
# aussi la catégorie "sols" si elle a été masquée ici.

from django.db import migrations


def masquer(apps, schema_editor):
    Abaque = apps.get_model("catalogue", "Abaque")
    Categorie = apps.get_model("catalogue", "Categorie")

    Abaque.objects.filter(slug="terzaghi").update(est_actif=False)

    # Une catégorie sans aucun abaque visible apparaîtrait vide à l'accueil.
    Categorie.objects.filter(slug="sols").exclude(abaques__est_actif=True).update(est_actif=False)


def reafficher(apps, schema_editor):
    # Rétablit l'état publié de 0003, sans condition : un masquage décidé
    # ensuite dans l'admin pour une autre raison serait aussi levé.
    apps.get_model("catalogue", "Abaque").objects.filter(slug="terzaghi").update(est_actif=True)
    apps.get_model("catalogue", "Categorie").objects.filter(slug="sols").update(est_actif=True)


class Migration(migrations.Migration):
    dependencies = [
        ("calcul", "0003_seed_terzaghi_ec3_beton_bois"),
    ]

    operations = [
        migrations.RunPython(masquer, reafficher),
    ]
