from django.db import migrations, models

from catalogue.recherche import texte_recherche


def remplir_recherche(apps, schema_editor):
    # Le modèle historique n'a pas le save() qui calcule ce champ.
    Abaque = apps.get_model("catalogue", "Abaque")
    for abaque in Abaque._base_manager.all():
        abaque.recherche = texte_recherche(abaque, champs=("nom", "reference_normative"))
        abaque.save(update_fields=["recherche"])


class Migration(migrations.Migration):

    dependencies = [
        ("catalogue", "0001_initial"),
        # Les abaques seedés par calcul.0003 doivent exister avant le remplissage.
        # Ne pas remplacer calcul.0003 par une migration de calcul plus récente :
        # si cette migration-là dépendait de catalogue.0002, le graphe ferait un cycle.
        ("calcul", "0003_seed_terzaghi_ec3_beton_bois"),
    ]

    operations = [
        migrations.AddField(
            model_name="abaque",
            name="recherche",
            field=models.TextField(
                blank=True,
                editable=False,
                help_text="Nom et référence normative normalisés, sur lesquels porte ?q= (AB-004).",
            ),
        ),
        migrations.RunPython(remplir_recherche, migrations.RunPython.noop),
    ]
