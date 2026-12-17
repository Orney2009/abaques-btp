import django.utils.timezone
from django.conf import settings
from django.db import migrations, models
from django.db.models import Count


def fusionner_doublons(apps, schema_editor):
    """Garde une entrée par couple (utilisateur, abaque) : la plus récente
    des entrées visibles, ou à défaut la plus récente des supprimées. On ne
    fait que des DELETE, jamais d'UPDATE : sur PostgreSQL, modifier des
    lignes portant des FK différées puis faire un ALTER TABLE dans la même
    transaction échoue (« pending trigger events »)."""
    HistoriqueConsultation = apps.get_model("historique", "HistoriqueConsultation")
    table = HistoriqueConsultation._meta.db_table

    if schema_editor.connection.vendor == "postgresql":
        # L'ancien code, encore servi pendant le déploiement, pourrait
        # recréer un doublon entre ce nettoyage et l'ajout de la contrainte.
        # Le verrou bloque les écritures jusqu'à la fin de la migration.
        # lock_timeout : derrière une transaction longue, la release échoue
        # franchement, à relancer, au lieu de bloquer toutes les écritures.
        with schema_editor.connection.cursor() as cursor:
            cursor.execute("SET LOCAL lock_timeout = '5s'")
            cursor.execute(f"LOCK TABLE {schema_editor.quote_name(table)} IN SHARE ROW EXCLUSIVE MODE")

    groupes = (
        HistoriqueConsultation.objects.values("utilisateur_id", "abaque_id")
        .annotate(n=Count("id"))
        .filter(n__gt=1)
    )
    for groupe in groupes.iterator():
        ids = list(
            HistoriqueConsultation.objects.filter(
                utilisateur_id=groupe["utilisateur_id"], abaque_id=groupe["abaque_id"]
            )
            .order_by("-est_actif", "-consulte_le", "id")
            .values_list("id", flat=True)
        )
        HistoriqueConsultation.objects.filter(id__in=ids[1:]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("catalogue", "0001_initial"),
        ("historique", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RunPython(fusionner_doublons, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="historiqueconsultation",
            name="consulte_le",
            field=models.DateTimeField(default=django.utils.timezone.now, editable=False),
        ),
        migrations.AddConstraint(
            model_name="historiqueconsultation",
            constraint=models.UniqueConstraint(
                fields=("utilisateur", "abaque"),
                name="historique_unique_utilisateur_abaque",
            ),
        ),
    ]
