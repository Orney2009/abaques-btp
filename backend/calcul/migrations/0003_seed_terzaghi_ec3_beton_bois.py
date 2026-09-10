# Complète le catalogue MVP (DTS section 5.5) avec les fiches Abaque
# restantes. Sources : docs/Abaques-BTP-docs/Sources-Abaques-MVP.md.
#
# - Flambement EC3 : formule fermée (calcul/formules.py), aucune donnée de
#   référence à saisir.
# - Terzaghi : Nq/Nc par formule fermée ("Terzaghi classique" tel que
#   défini par Sources-Abaques-MVP.md section 6 = Reissner/Prandtl, formule
#   déjà codée). Nγ n'a PAS de forme fermée universellement admise pour
#   cette même convention — les référentiels concurrents (NF P94-261,
#   EC7 Annexe D) que le projet a explicitement écartés donnent des
#   valeurs allant du simple au double. Aucune table Nγ n'est donc seedée
#   ici : c'est un choix normatif, pas une simple transcription, qui
#   revient à Orlando (abaque volontairement laissé "vide" — DTS 7.3).
# - Classes de béton EC2 (Table 3.1) et classes de bois EN 338 : données
#   reprises de calculs-eurocodes.com/materiaux/{beton,bois}, la source
#   française citée par Sources-Abaques-MVP.md (sections 1 et 5) —
#   recoupées avec les valeurs usuellement publiées de ces tables
#   normatives. Pas le texte officiel AFNOR lui-même (payant).

from django.db import migrations

BETON = [
    # (classe, fck, fcm, fctk, fctm, Ecm) — MPa sauf Ecm en GPa
    ("C12/15", 12, 20, 1.1, 1.6, 27),
    ("C16/20", 16, 24, 1.3, 1.9, 29),
    ("C20/25", 20, 28, 1.5, 2.2, 30),
    ("C25/30", 25, 33, 1.8, 2.6, 31),
    ("C30/37", 30, 38, 2.0, 2.9, 33),
    ("C35/45", 35, 43, 2.2, 3.2, 34),
    ("C40/50", 40, 48, 2.5, 3.5, 35),
    ("C45/55", 45, 53, 2.7, 3.8, 36),
    ("C50/60", 50, 58, 2.9, 4.1, 37),
    ("C55/67", 55, 63, 3.0, 4.2, 38),
    ("C60/75", 60, 68, 3.1, 4.4, 39),
    ("C70/85", 70, 78, 3.2, 4.6, 41),
    ("C80/95", 80, 88, 3.4, 4.8, 42),
    ("C90/105", 90, 98, 3.5, 5.0, 44),
]

BOIS_RESINEUX = [
    # (classe, fm_k, ft0_k, fc0_k, E0_mean_GPa, rho_k) — MPa sauf indiqué
    ("C14", 14, 8, 16, 7, 290),
    ("C16", 16, 10, 17, 8, 310),
    ("C18", 18, 11, 18, 9, 320),
    ("C20", 20, 12, 19, 9.5, 330),
    ("C22", 22, 13, 20, 10, 340),
    ("C24", 24, 14, 21, 11, 350),
    ("C27", 27, 16, 22, 11.5, 370),
    ("C30", 30, 18, 23, 12, 380),
    ("C35", 35, 21, 25, 13, 400),
    ("C40", 40, 24, 26, 14, 420),
    ("C45", 45, 27, 27, 15, 440),
    ("C50", 50, 30, 29, 16, 460),
]

BOIS_FEUILLUS = [
    ("D18", 18, 11, 18, 9.5, 475),
    ("D24", 24, 14, 21, 10, 485),
    ("D30", 30, 18, 23, 11, 530),
    ("D35", 35, 21, 25, 12, 540),
    ("D40", 40, 24, 26, 13, 550),
    ("D50", 50, 30, 29, 14, 620),
    ("D60", 60, 36, 32, 17, 700),
    ("D70", 70, 42, 34, 20, 900),
]

SOURCE_BETON = "calculs-eurocodes.com/materiaux/beton (EC2 Table 3.1)"
SOURCE_BOIS = "calculs-eurocodes.com/materiaux/bois (EN 338)"


def creer_abaque(Categorie, Abaque, categorie_slug, categorie_nom, ordre_categorie, **champs):
    categorie, _ = Categorie.objects.get_or_create(
        slug=categorie_slug, defaults={"nom": categorie_nom, "ordre_affichage": ordre_categorie}
    )
    abaque, _ = Abaque.objects.get_or_create(slug=champs.pop("slug"), defaults={"categorie": categorie, **champs})
    return abaque


def creer_donnees(apps, schema_editor):
    Categorie = apps.get_model("catalogue", "Categorie")
    Abaque = apps.get_model("catalogue", "Abaque")
    AbaqueDonnee = apps.get_model("calcul", "AbaqueDonnee")

    creer_abaque(
        Categorie, Abaque, "acier", "Acier", 2,
        slug="flambement-ec3",
        nom="Flambement EC3",
        type_interaction="interpolation",
        slug_calcul="flambement_ec3",
        reference_normative="NF EN 1993-1-1 §6.3.1",
        description=(
            "Coefficient de réduction χ pour flambement, courbes a0 à d. "
            "Formule fermée (χ = 1/(Φ+√(Φ²−λ̄²))) — aucune donnée de référence à saisir."
        ),
    )

    creer_abaque(
        Categorie, Abaque, "sols", "Sols", 3,
        slug="terzaghi",
        nom="Capacité portante Terzaghi",
        type_interaction="interpolation",
        slug_calcul="terzaghi",
        reference_normative="Terzaghi (1943)",
        description=(
            "Facteurs de portance Nq, Nc (formule fermée) et Nγ (table de "
            "référence à saisir). ⚠️ Nγ n'a pas de forme fermée admise pour "
            "cette convention — NF P94-261 et EC7 Annexe D, écartés par ce "
            "projet, donnent des valeurs allant du simple au double "
            "(Sources-Abaques-MVP.md section 6). Table à compléter."
        ),
    )
    # Nγ : décision normative laissée à Orlando (voir description ci-dessus),
    # volontairement aucune AbaqueDonnee créée pour terzaghi.

    beton = creer_abaque(
        Categorie, Abaque, "beton-arme", "Béton armé", 1,
        slug="classes-beton-ec2",
        nom="Classes de béton EC2",
        type_interaction="valeur_derivee",
        reference_normative="NF EN 1992-1-1 Table 3.1",
        description=f"Caractéristiques du béton par classe de résistance. Source : {SOURCE_BETON}.",
    )
    if not AbaqueDonnee.objects.filter(abaque=beton).exists():
        for ordre, (classe, fck, fcm, fctk, fctm, ecm) in enumerate(BETON):
            AbaqueDonnee.objects.create(
                abaque=beton,
                cle=classe,
                ordre=ordre,
                valeurs={"fck_mpa": fck, "fcm_mpa": fcm, "fctk_mpa": fctk, "fctm_mpa": fctm, "Ecm_gpa": ecm},
            )

    bois = creer_abaque(
        Categorie, Abaque, "bois", "Bois", 4,
        slug="classes-bois-en338",
        nom="Classes de bois EN 338",
        type_interaction="consultation",
        reference_normative="NF EN 338:2009",
        description=f"Classes de résistance du bois, résineux (C) et feuillus (D). Source : {SOURCE_BOIS}.",
    )
    if not AbaqueDonnee.objects.filter(abaque=bois).exists():
        ordre = 0
        for essence, table in (("resineux", BOIS_RESINEUX), ("feuillu", BOIS_FEUILLUS)):
            for classe, fmk, ft0k, fc0k, e0mean, rhok in table:
                AbaqueDonnee.objects.create(
                    abaque=bois,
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


def supprimer_donnees(apps, schema_editor):
    apps.get_model("catalogue", "Abaque").objects.filter(
        slug__in=["flambement-ec3", "terzaghi", "classes-beton-ec2", "classes-bois-en338"]
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("calcul", "0002_seed_profiles_acier"),
        ("catalogue", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(creer_donnees, supprimer_donnees),
    ]
