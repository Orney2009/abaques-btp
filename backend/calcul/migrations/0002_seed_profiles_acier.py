# Données de référence sourcées (DTS section 5.1 — tableau de référence pur).
#
# Source : Catalogue ArcelorMittal — Sections et Aciers Marchands 2024-1
# (https://sections.arcelormittal.com/repository2/Sections/Sections_MB_ArcelorMittal_FR_EN_DE.pdf),
# pages 48-61. Choisie comme la source la plus fiable du lot par
# Sources-Abaques-MVP.md section 3 (catalogue fabricant officiel, géométrie
# stable, non sujette à interprétation normative) — contrairement aux
# autres tableaux de référence (béton EC2, bois EN 338, Nγ Terzaghi),
# laissés vides pour saisie/validation par Orlando.
#
# Dimensions (h/b/tw/tf en mm, A en cm², G en kg/m) uniquement — les
# caractéristiques de section (Iy, Wply, iy...) ne sont pas reprises ici
# pour limiter le risque de transcription sur des tableaux denses (risque
# R2 du PRD) ; à compléter depuis la même source si besoin.

from django.db import migrations

IPE = [
    ("IPE80", 80, 46, 3.8, 5.2, 7.64, 6.0),
    ("IPE100", 100, 55, 4.1, 5.7, 10.3, 8.1),
    ("IPE120", 120, 64, 4.4, 6.3, 13.2, 10.4),
    ("IPE140", 140, 73, 4.7, 6.9, 16.4, 12.9),
    ("IPE160", 160, 82, 5.0, 7.4, 20.1, 15.8),
    ("IPE180", 180, 91, 5.3, 8.0, 23.9, 18.8),
    ("IPE200", 200, 100, 5.6, 8.5, 28.5, 22.4),
    ("IPE220", 220, 110, 5.9, 9.2, 33.4, 26.2),
    ("IPE240", 240, 120, 6.2, 9.8, 39.1, 30.7),
    ("IPE270", 270, 135, 6.6, 10.2, 45.9, 36.1),
    ("IPE300", 300, 150, 7.1, 10.7, 53.8, 42.2),
    ("IPE330", 330, 160, 7.5, 11.5, 62.6, 49.1),
    ("IPE360", 360, 170, 8.0, 12.7, 72.7, 57.1),
    ("IPE400", 400, 180, 8.6, 13.5, 84.5, 66.3),
    ("IPE450", 450, 190, 9.4, 14.6, 98.8, 77.6),
    ("IPE500", 500, 200, 10.2, 16.0, 115.5, 90.7),
    ("IPE550", 550, 210, 11.1, 17.2, 134.4, 106.0),
    ("IPE600", 600, 220, 12.0, 19.0, 156.0, 122.0),
]

HEA = [
    ("HEA100", 96, 100, 5.0, 8.0, 21.2, 16.7),
    ("HEA120", 114, 120, 5.0, 8.0, 25.3, 19.9),
    ("HEA140", 133, 140, 5.5, 8.5, 31.4, 24.7),
    ("HEA160", 152, 160, 6.0, 9.0, 38.8, 30.4),
    ("HEA180", 171, 180, 6.0, 9.5, 45.3, 35.5),
    ("HEA200", 190, 200, 6.5, 10.0, 53.8, 42.3),
    ("HEA220", 210, 220, 7.0, 11.0, 64.3, 50.5),
    ("HEA240", 230, 240, 7.5, 12.0, 76.8, 60.3),
    ("HEA260", 250, 260, 7.5, 12.5, 86.8, 68.2),
    ("HEA280", 270, 280, 8.0, 13.0, 97.3, 76.4),
    ("HEA300", 290, 300, 8.5, 14.0, 112.5, 88.3),
]

HEB = [
    ("HEB100", 100, 100, 6.0, 10.0, 26.0, 20.4),
    ("HEB120", 120, 120, 6.5, 11.0, 34.0, 26.7),
    ("HEB140", 140, 140, 7.0, 12.0, 43.0, 33.7),
    ("HEB160", 160, 160, 8.0, 13.0, 54.3, 42.6),
    ("HEB180", 180, 180, 8.5, 14.0, 65.3, 51.2),
    ("HEB200", 200, 200, 9.0, 15.0, 78.1, 61.3),
    ("HEB220", 220, 220, 9.5, 16.0, 91.0, 71.5),
    ("HEB240", 240, 240, 10.0, 17.0, 106.0, 83.2),
    ("HEB260", 260, 260, 10.0, 17.5, 118.4, 93.0),
    ("HEB280", 280, 280, 10.5, 18.0, 131.4, 103.0),
    ("HEB300", 300, 300, 11.0, 19.0, 149.1, 117.0),
]

SOURCE = (
    "Catalogue ArcelorMittal — Sections et Aciers Marchands 2024-1 "
    "(sections.arcelormittal.com), pages 48-61"
)


def creer_donnees(apps, schema_editor):
    Categorie = apps.get_model("catalogue", "Categorie")
    Abaque = apps.get_model("catalogue", "Abaque")
    AbaqueDonnee = apps.get_model("calcul", "AbaqueDonnee")

    acier, _ = Categorie.objects.get_or_create(slug="acier", defaults={"nom": "Acier", "ordre_affichage": 2})
    abaque, _ = Abaque.objects.get_or_create(
        slug="profiles-ipe-hea-heb",
        defaults={
            "categorie": acier,
            "nom": "Profilés IPE / HEA / HEB",
            "type_interaction": "consultation",
            "reference_normative": "EN 10365:2017",
            "description": f"Dimensions et masse linéique des profilés en I à ailes parallèles. Source : {SOURCE}.",
        },
    )

    if AbaqueDonnee.objects.filter(abaque=abaque).exists():
        return

    ordre = 0
    for famille, table in (("IPE", IPE), ("HEA", HEA), ("HEB", HEB)):
        for nom, h, b, tw, tf, a, g in table:
            AbaqueDonnee.objects.create(
                abaque=abaque,
                cle=nom,
                ordre=ordre,
                valeurs={"famille": famille, "h_mm": h, "b_mm": b, "tw_mm": tw, "tf_mm": tf, "A_cm2": a, "G_kg_m": g},
            )
            ordre += 1


def supprimer_donnees(apps, schema_editor):
    apps.get_model("catalogue", "Abaque").objects.filter(slug="profiles-ipe-hea-heb").delete()


class Migration(migrations.Migration):
    dependencies = [
        ("calcul", "0001_initial"),
        ("catalogue", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(creer_donnees, supprimer_donnees),
    ]
