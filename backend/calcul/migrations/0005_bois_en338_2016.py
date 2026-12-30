# #44, AB-010 : l'abaque bois passe de NF EN 338:2009 à NF EN 338:2016,
# classes C (tableau 1) et D (tableau 3) ; les classes T (tableau 2) sont
# hors périmètre (décision d'Orlando). La norme est payante : valeurs
# recoupées sur au moins deux sources secondaires citant l'édition 2016,
# listées dans docs/ecarts/AB-010-bois-en338-2016.md. Source unique
# (Blueprints), retenue par Orlando : ft,0,k de D18, D24, D27, D45, D50,
# D55, D65, D70, D75, D80 (règle EN 384 ft,0,k = 0,6·fm,k) et E0,mean de D27.
#
# Les 20 lignes 2009 sont désactivées (est_actif) et non supprimées : elles
# restent consultables dans l'admin et la migration inverse les rétablit.

from django.db import migrations

from catalogue.recherche import texte_recherche

SLUG = "classes-bois-en338"

RESINEUX = [
    # (classe, fm_k, ft0_k, fc0_k, E0_mean_GPa, rho_k) — MPa sauf indiqué, rho_k en kg/m³
    ("C14", 14, 7.2, 16, 7.0, 290),
    ("C16", 16, 8.5, 17, 8.0, 310),
    ("C18", 18, 10, 18, 9.0, 320),
    ("C20", 20, 11.5, 19, 9.5, 330),
    ("C22", 22, 13, 20, 10.0, 340),
    ("C24", 24, 14.5, 21, 11.0, 350),
    ("C27", 27, 16.5, 22, 11.5, 360),
    ("C30", 30, 19, 24, 12.0, 380),
    ("C35", 35, 22.5, 25, 13.0, 390),
    ("C40", 40, 26, 27, 14.0, 400),
    ("C45", 45, 30, 29, 15.0, 410),
    ("C50", 50, 33.5, 30, 16.0, 430),
]

FEUILLUS = [
    ("D18", 18, 11, 18, 9.5, 475),
    ("D24", 24, 14, 21, 10.0, 485),
    ("D27", 27, 16, 22, 10.5, 510),
    ("D30", 30, 18, 24, 11.0, 530),
    ("D35", 35, 21, 25, 12.0, 540),
    ("D40", 40, 24, 27, 13.0, 550),
    ("D45", 45, 27, 29, 13.5, 580),
    ("D50", 50, 30, 30, 14.0, 620),
    ("D55", 55, 33, 32, 15.5, 660),
    ("D60", 60, 36, 33, 17.0, 700),
    ("D65", 65, 39, 35, 18.5, 750),
    ("D70", 70, 42, 36, 20.0, 800),
    ("D75", 75, 45, 37, 22.0, 850),
    ("D80", 80, 48, 38, 24.0, 900),
]

CLES_2016 = [ligne[0] for ligne in RESINEUX + FEUILLUS]
CLES_2009 = ["C14", "C16", "C18", "C20", "C22", "C24", "C27", "C30", "C35", "C40", "C45", "C50",
             "D18", "D24", "D30", "D35", "D40", "D50", "D60", "D70"]

DESCRIPTION_2016 = (
    "Classes de résistance du bois, résineux (C, tableau 1) et feuillus (D, tableau 3). "
    "Sources : valeurs recoupées sur des publications qui reproduisent NF EN 338:2016 "
    "(bibliothèque Blueprints, Swedish Wood 2022, manuel RTU, Informationsdienst Holz 2017…)."
)
DESCRIPTION_2009 = (
    "Classes de résistance du bois, résineux (C) et feuillus (D). "
    "Source : calculs-eurocodes.com/materiaux/bois (EN 338)."
)


def changer_reference(abaque, reference, description):
    # update() ne passe pas par save() : `recherche` (nom + norme) se recalcule ici.
    abaque.reference_normative = reference
    abaque.description = description
    abaque.recherche = texte_recherche(abaque, champs=("nom", "reference_normative"))
    abaque.save(update_fields=["reference_normative", "description", "recherche"])


def passer_a_2016(apps, schema_editor):
    Abaque = apps.get_model("catalogue", "Abaque")
    AbaqueDonnee = apps.get_model("calcul", "AbaqueDonnee")

    abaque = Abaque.objects.filter(slug=SLUG).first()
    # Déjà en 2016 (saisie manuelle dans l'admin) : recréer les lignes ferait des doublons.
    if abaque is None or abaque.reference_normative == "NF EN 338:2016":
        return

    changer_reference(abaque, "NF EN 338:2016", DESCRIPTION_2016)
    AbaqueDonnee.objects.filter(abaque=abaque, est_actif=True, cle__in=CLES_2009).update(est_actif=False)

    ordre = 0
    for essence, table in (("resineux", RESINEUX), ("feuillu", FEUILLUS)):
        for classe, fmk, ft0k, fc0k, e0mean, rhok in table:
            AbaqueDonnee.objects.create(
                abaque=abaque,
                cle=classe,
                ordre=ordre,
                valeurs={
                    "essence": essence,
                    "fm_k_mpa": fmk,
                    "ft0_k_mpa": ft0k,
                    "fc0_k_mpa": fc0k,
                    "E0_mean_gpa": e0mean,
                    "rho_k_kg_m3": rhok,
                },
            )
            ordre += 1


def revenir_a_2009(apps, schema_editor):
    Abaque = apps.get_model("catalogue", "Abaque")
    AbaqueDonnee = apps.get_model("calcul", "AbaqueDonnee")

    abaque = Abaque.objects.filter(slug=SLUG).first()
    if abaque is None:
        return

    # Limité aux clés des deux éditions pour épargner les autres saisies de
    # l'admin. Limite assumée : une ligne 2009 qu'il aurait désactivée avant
    # 0005 ne se distingue pas des autres et revient aussi ; de même, si la
    # base était déjà en 2016 avant 0005 (garde ci-dessus), l'inverse la
    # ramène quand même en 2009.
    AbaqueDonnee.objects.filter(abaque=abaque, est_actif=True, cle__in=CLES_2016).delete()
    AbaqueDonnee.objects.filter(abaque=abaque, est_actif=False, cle__in=CLES_2009).update(est_actif=True)
    changer_reference(abaque, "NF EN 338:2009", DESCRIPTION_2009)


class Migration(migrations.Migration):
    dependencies = [
        ("calcul", "0004_masquer_terzaghi"),
        # En prod, catalogue/0002 (champ `recherche`, AB-005) est déjà appliquée :
        # on la place avant pour que ce cas soit aussi celui des tests.
        ("catalogue", "0002_abaque_recherche"),
    ]

    operations = [
        migrations.RunPython(passer_a_2016, revenir_a_2009),
    ]
