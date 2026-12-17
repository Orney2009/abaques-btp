from django.core.management import call_command
from django.db import migrations


def creer_table_cache(apps, schema_editor):
    # AB-004 : la table du DatabaseCache n'est pas un modèle, `migrate` ne la
    # crée pas seul. La créer ici évite une étape manuelle (dev, Docker,
    # release_command Fly) dont l'oubli ferait tomber /auth/token/ en 500.
    call_command("createcachetable", database=schema_editor.connection.alias)


class Migration(migrations.Migration):
    dependencies = []

    operations = [migrations.RunPython(creer_table_cache, migrations.RunPython.noop)]
