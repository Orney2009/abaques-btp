from django.db import migrations, models

from catalogue.recherche import normaliser


def remplir_recherche(apps, schema_editor):
    # Le modèle historique n'a pas le save() qui calcule ce champ : le calcul est
    # refait ici, à garder identique à Abaque.save().
    Abaque = apps.get_model("catalogue", "Abaque")
    for abaque in Abaque._base_manager.all():
        abaque.recherche = normaliser("\n".join([abaque.nom or "", abaque.reference_normative or ""]))
        abaque.save(update_fields=["recherche"])


class Migration(migrations.Migration):

    dependencies = [
        ("catalogue", "0001_initial"),
        # Les abaques seedés par calcul.0003 doivent exister avant le remplissage.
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
