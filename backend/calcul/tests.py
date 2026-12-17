from django.contrib.auth import get_user_model
from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from catalogue.models import Abaque, Categorie

from .formules import ValeurHorsPlage, executer, flambement_ec3, terzaghi
from .models import AbaqueDonnee

Utilisateur = get_user_model()


def creer_abaque(**kwargs):
    # Slugs/noms distincts des données réelles seedées par migration
    # (calcul 0002/0003) pour ne jamais entrer en collision avec elles.
    categorie, _ = Categorie.objects.get_or_create(slug="sols-test", defaults={"nom": "Sols test"})
    kwargs.setdefault("nom", "Capacité portante Terzaghi (test)")
    kwargs.setdefault("slug", "terzaghi-test")
    kwargs.setdefault("type_interaction", Abaque.TypeInteraction.INTERPOLATION)
    kwargs.setdefault("slug_calcul", "terzaghi")
    return Abaque.objects.create(categorie=categorie, **kwargs)


class TerzaghiFormuleTests(APITestCase):
    def setUp(self):
        self.abaque = creer_abaque()
        # Table Nγ volontairement synthétique (chiffres ronds) : les valeurs
        # normatives réelles restent à saisir/valider par Orlando (cf.
        # Sources-Abaques-MVP.md — aucune source encore fiabilisée).
        for phi, n_gamma in [(0, 0), (20, 10), (40, 30)]:
            AbaqueDonnee.objects.create(abaque=self.abaque, cle=str(phi), valeurs={"phi": phi, "n_gamma": n_gamma})

    def test_nq_nc_valeurs_connues(self):
        resultat = terzaghi(self.abaque, {"phi": 30})
        self.assertAlmostEqual(resultat["resultat"]["nq"], 18.4, places=1)
        self.assertAlmostEqual(resultat["resultat"]["nc"], 30.14, places=1)

    def test_nq_nc_a_phi_zero_utilise_la_limite_de_prandtl(self):
        resultat = terzaghi(self.abaque, {"phi": 0})
        self.assertAlmostEqual(resultat["resultat"]["nq"], 1.0, places=2)
        self.assertAlmostEqual(resultat["resultat"]["nc"], 5.14, places=2)

    def test_n_gamma_interpole_lineairement(self):
        resultat = terzaghi(self.abaque, {"phi": 10})
        self.assertAlmostEqual(resultat["resultat"]["n_gamma"], 5.0, places=6)

    def test_n_gamma_sur_un_point_exact_de_la_table(self):
        resultat = terzaghi(self.abaque, {"phi": 20})
        self.assertEqual(resultat["resultat"]["n_gamma"], 10)

    def test_phi_hors_plage_de_la_table_leve_une_erreur(self):
        with self.assertRaises(ValeurHorsPlage):
            terzaghi(self.abaque, {"phi": 60})

    def test_phi_manquant_leve_une_erreur(self):
        with self.assertRaises(ValeurHorsPlage):
            terzaghi(self.abaque, {})

    def test_table_vide_leve_une_erreur(self):
        abaque_sans_donnees = creer_abaque(slug="terzaghi-test-2", nom="Terzaghi test 2")
        with self.assertRaises(ValeurHorsPlage):
            terzaghi(abaque_sans_donnees, {"phi": 20})

    def test_courbe_couvre_la_plage_de_la_table(self):
        resultat = terzaghi(self.abaque, {"phi": 20})
        self.assertEqual(resultat["courbe"][0]["phi"], 0)
        self.assertEqual(resultat["courbe"][-1]["phi"], 40)
        self.assertEqual(len(resultat["courbe"]), 21)


class FlambementEc3FormuleTests(APITestCase):
    def setUp(self):
        self.abaque = creer_abaque(slug="flambement-ec3-test", nom="Flambement EC3 (test)", slug_calcul="flambement_ec3")

    def test_chi_vaut_1_a_lambda_0_2(self):
        resultat = flambement_ec3(self.abaque, {"lambda_barre": 0.2, "courbe": "b"})
        self.assertAlmostEqual(resultat["resultat"]["chi"], 1.0, places=6)

    def test_chi_valeurs_connues_courbe_b(self):
        resultat = flambement_ec3(self.abaque, {"lambda_barre": 1.0, "courbe": "b"})
        self.assertAlmostEqual(resultat["resultat"]["chi"], 0.597, places=3)
        self.assertEqual(resultat["resultat"]["alpha"], 0.34)

    def test_courbe_plus_defavorable_donne_un_chi_plus_bas(self):
        chi_a0 = flambement_ec3(self.abaque, {"lambda_barre": 1.5, "courbe": "a0"})["resultat"]["chi"]
        chi_d = flambement_ec3(self.abaque, {"lambda_barre": 1.5, "courbe": "d"})["resultat"]["chi"]
        self.assertGreater(chi_a0, chi_d)

    def test_courbe_inconnue_leve_une_erreur(self):
        with self.assertRaises(ValeurHorsPlage):
            flambement_ec3(self.abaque, {"lambda_barre": 1.0, "courbe": "z"})

    def test_lambda_negatif_leve_une_erreur(self):
        with self.assertRaises(ValeurHorsPlage):
            flambement_ec3(self.abaque, {"lambda_barre": -1, "courbe": "b"})

    def test_chi_ne_depasse_jamais_1(self):
        resultat = flambement_ec3(self.abaque, {"lambda_barre": 0.05, "courbe": "a0"})
        self.assertLessEqual(resultat["resultat"]["chi"], 1.0)


class ExecuterDispatchTests(APITestCase):
    def test_valeur_derivee_fait_une_recherche_par_cle(self):
        categorie = Categorie.objects.create(nom="Béton armé test", slug="beton-arme-test")
        abaque = Abaque.objects.create(
            categorie=categorie,
            nom="Classes de béton EC2 (test)",
            slug="classes-beton-ec2-test",
            type_interaction=Abaque.TypeInteraction.VALEUR_DERIVEE,
        )
        AbaqueDonnee.objects.create(abaque=abaque, cle="C25/30", valeurs={"fck": 25, "fctm": 2.6})

        resultat = executer(abaque, {"cle": "C25/30"})

        self.assertEqual(resultat["resultat"], {"fck": 25, "fctm": 2.6})

    def test_consultation_ne_propose_pas_de_calcul(self):
        categorie = Categorie.objects.create(nom="Bois test", slug="bois-test")
        abaque = Abaque.objects.create(
            categorie=categorie,
            nom="Classes de bois EN 338 (test)",
            slug="classes-bois-test",
            type_interaction=Abaque.TypeInteraction.CONSULTATION,
        )
        with self.assertRaises(ValeurHorsPlage):
            executer(abaque, {})


class AbaqueDonneeEndpointTests(APITestCase):
    def setUp(self):
        self.admin = Utilisateur.objects.create_superuser(email="admin@example.com", password="motdepasse123")
        self.abaque = creer_abaque()
        self.donnee = AbaqueDonnee.objects.create(abaque=self.abaque, cle="20", valeurs={"phi": 20, "n_gamma": 10})

    def test_liste_publique(self):
        response = self.client.get(reverse("abaque-donnee-list-create", args=[self.abaque.slug]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_creation_refusee_a_un_anonyme(self):
        response = self.client.post(
            reverse("abaque-donnee-list-create", args=[self.abaque.slug]), {"cle": "30", "valeurs": {}}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_creation_par_un_admin(self):
        self.client.force_authenticate(self.admin)
        payload = {"cle": "30", "valeurs": {"phi": 30, "n_gamma": 20}}
        response = self.client.post(
            reverse("abaque-donnee-list-create", args=[self.abaque.slug]), payload, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(self.abaque.donnees.count(), 2)

    def test_delete_par_un_admin_est_une_suppression_logique(self):
        self.client.force_authenticate(self.admin)
        response = self.client.delete(
            reverse("abaque-donnee-detail", args=[self.abaque.slug, self.donnee.id])
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.donnee.refresh_from_db()
        self.assertFalse(self.donnee.est_actif)


class CalculerEndpointTests(APITestCase):
    def setUp(self):
        self.abaque = creer_abaque()
        AbaqueDonnee.objects.create(abaque=self.abaque, cle="20", valeurs={"phi": 20, "n_gamma": 10})
        AbaqueDonnee.objects.create(abaque=self.abaque, cle="40", valeurs={"phi": 40, "n_gamma": 30})

    def test_calcul_public_reussi(self):
        response = self.client.post(reverse("abaque-calculer", args=[self.abaque.slug]), {"phi": 30}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("nq", response.data["resultat"])

    def test_parametre_invalide_retourne_400_sans_planter(self):
        response = self.client.post(reverse("abaque-calculer", args=[self.abaque.slug]), {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["error"]["code"], "calcul_impossible")


class TerzaghiMasqueTests(APITestCase):
    """#43 : l'abaque seedé `terzaghi` reste masqué tant que la table Nγ n'est pas saisie."""

    def test_absent_de_la_liste_et_de_la_recherche(self):
        slugs = [a["slug"] for a in self.client.get(reverse("abaque-list-create")).data]
        self.assertNotIn("terzaghi", slugs)
        self.assertIn("classes-beton-ec2", slugs)

        recherche = self.client.get(reverse("abaque-list-create"), {"q": "Terzaghi"})
        self.assertEqual(recherche.data, [])

    def test_categorie_sols_absente_des_categories(self):
        slugs = [c["slug"] for c in self.client.get(reverse("categorie-list-create")).data]
        self.assertNotIn("sols", slugs)
        self.assertIn("beton-arme", slugs)

    def test_url_directe_renvoie_introuvable(self):
        response = self.client.get(reverse("abaque-detail", args=["terzaghi"]))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data["error"]["code"], "not_found")

    def test_calcul_refuse(self):
        response = self.client.post(reverse("abaque-calculer", args=["terzaghi"]), {"phi": 30}, format="json")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data["error"]["code"], "not_found")

    def test_donnees_non_exposees(self):
        response = self.client.get(reverse("abaque-donnee-list-create", args=["terzaghi"]))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data["error"]["code"], "not_found")

    def test_modification_des_donnees_refusee_meme_a_l_admin_api(self):
        admin = Utilisateur.objects.create_superuser(email="admin@example.com", password="motdepasse123")
        self.client.force_authenticate(admin)
        donnee = AbaqueDonnee.objects.create(
            abaque=Abaque.tous_les_objets.get(slug="terzaghi"), cle="30", valeurs={"phi": 30, "n_gamma": 20}
        )
        url = reverse("abaque-donnee-detail", args=["terzaghi", donnee.id])

        for response in (self.client.patch(url, {"cle": "31"}, format="json"), self.client.delete(url)):
            self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
            self.assertEqual(response.data["error"]["code"], "not_found")

    # Le stockage à manifeste de la prod exige collectstatic ; l'admin rend du HTML.
    @override_settings(STORAGES={"staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}})
    def test_admin_django_peut_saisir_nγ_sur_l_abaque_masque(self):
        admin = Utilisateur.objects.create_superuser(email="admin@example.com", password="motdepasse123")
        self.client.force_login(admin)
        abaque = Abaque.tous_les_objets.get(slug="terzaghi")

        response = self.client.post(
            reverse("admin:calcul_abaquedonnee_add"),
            {"abaque": abaque.pk, "cle": "30", "valeurs": '{"phi": 30, "n_gamma": 20}', "ordre": 0, "est_actif": "on"},
        )

        self.assertEqual(response.status_code, status.HTTP_302_FOUND)
        self.assertTrue(AbaqueDonnee.objects.filter(abaque=abaque, cle="30").exists())

    def test_reactivation_par_l_admin_republie_l_abaque(self):
        abaque = Abaque.tous_les_objets.get(slug="terzaghi")
        # Table Nγ synthétique : seul compte ici le retour de l'abaque dans l'API.
        AbaqueDonnee.objects.create(abaque=abaque, cle="20", valeurs={"phi": 20, "n_gamma": 10})
        AbaqueDonnee.objects.create(abaque=abaque, cle="40", valeurs={"phi": 40, "n_gamma": 30})

        # Ce que fait l'admin Django en cochant est_actif (AB-009).
        for objet in (abaque.categorie, abaque):
            objet.est_actif = True
            objet.save()

        self.assertIn("sols", [c["slug"] for c in self.client.get(reverse("categorie-list-create")).data])
        self.assertEqual(self.client.get(reverse("abaque-detail", args=["terzaghi"])).status_code, status.HTTP_200_OK)
        calcul = self.client.post(reverse("abaque-calculer", args=["terzaghi"]), {"phi": 30}, format="json")
        self.assertEqual(calcul.status_code, status.HTTP_200_OK)
        self.assertIn("n_gamma", calcul.data["resultat"])


class ClassesBoisEN338Tests(APITestCase):
    """#44 : l'abaque bois suit NF EN 338:2016, classes C (tableau 1) et D (tableau 3)."""

    def donnees_par_classe(self):
        response = self.client.get(reverse("abaque-donnee-list-create", args=["classes-bois-en338"]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        return {d["cle"]: d["valeurs"] for d in response.data}

    def test_reference_normative_2016(self):
        response = self.client.get(reverse("abaque-detail", args=["classes-bois-en338"]))
        self.assertEqual(response.data["reference_normative"], "NF EN 338:2016")
        self.assertNotIn("2009", response.data["description"])

    def test_recherche_par_norme_trouve_l_edition_2016(self):
        # Champ `recherche` (AB-005) calculé par catalogue/0002 : 0005 doit le recalculer.
        trouves = [a["slug"] for a in self.client.get(reverse("abaque-list-create"), {"q": "338:2016"}).data]
        self.assertEqual(trouves, ["classes-bois-en338"])
        self.assertEqual(self.client.get(reverse("abaque-list-create"), {"q": "338:2009"}).data, [])

    def test_classes_c_puis_d_dans_l_ordre_de_la_norme(self):
        response = self.client.get(reverse("abaque-donnee-list-create", args=["classes-bois-en338"]))
        cles = [d["cle"] for d in response.data]
        self.assertEqual(
            cles,
            ["C14", "C16", "C18", "C20", "C22", "C24", "C27", "C30", "C35", "C40", "C45", "C50",
             "D18", "D24", "D27", "D30", "D35", "D40", "D45", "D50", "D55", "D60", "D65", "D70", "D75", "D80"],
        )

    def test_valeurs_de_reference_de_toutes_les_classes(self):
        donnees = self.donnees_par_classe()
        # NF EN 338:2016, tableaux 1 (C) et 3 (D) : (fm_k, ft0_k, fc0_k, E0_mean, rho_k),
        # sources dans docs/ecarts/AB-010-bois-en338-2016.md.
        attendus = {
            "C14": (14, 7.2, 16, 7.0, 290), "C16": (16, 8.5, 17, 8.0, 310),
            "C18": (18, 10, 18, 9.0, 320), "C20": (20, 11.5, 19, 9.5, 330),
            "C22": (22, 13, 20, 10.0, 340), "C24": (24, 14.5, 21, 11.0, 350),
            "C27": (27, 16.5, 22, 11.5, 360), "C30": (30, 19, 24, 12.0, 380),
            "C35": (35, 22.5, 25, 13.0, 390), "C40": (40, 26, 27, 14.0, 400),
            "C45": (45, 30, 29, 15.0, 410), "C50": (50, 33.5, 30, 16.0, 430),
            "D18": (18, 11, 18, 9.5, 475), "D24": (24, 14, 21, 10.0, 485),
            "D27": (27, 16, 22, 10.5, 510), "D30": (30, 18, 24, 11.0, 530),
            "D35": (35, 21, 25, 12.0, 540), "D40": (40, 24, 27, 13.0, 550),
            "D45": (45, 27, 29, 13.5, 580), "D50": (50, 30, 30, 14.0, 620),
            "D55": (55, 33, 32, 15.5, 660), "D60": (60, 36, 33, 17.0, 700),
            "D65": (65, 39, 35, 18.5, 750), "D70": (70, 42, 36, 20.0, 800),
            "D75": (75, 45, 37, 22.0, 850), "D80": (80, 48, 38, 24.0, 900),
        }
        self.assertEqual(set(donnees), set(attendus))
        for classe, (fm, ft, fc, e, rho) in attendus.items():
            with self.subTest(classe=classe):
                self.assertEqual(
                    donnees[classe],
                    {"essence": "resineux" if classe.startswith("C") else "feuillu",
                     "fm_k_mpa": fm, "ft0_k_mpa": ft, "fc0_k_mpa": fc,
                     "E0_mean_gpa": e, "rho_k_kg_m3": rho},
                )

    def test_lignes_2009_conservees_mais_desactivees(self):
        lignes = AbaqueDonnee.tous_les_objets.filter(abaque__slug="classes-bois-en338")
        self.assertEqual(lignes.filter(est_actif=True).count(), 26)
        anciennes = lignes.filter(est_actif=False)
        self.assertEqual(anciennes.count(), 20)
        # Valeur 2009 de C24 (ft,0,k = 14), passée à 14,5 en 2016.
        self.assertEqual(anciennes.get(cle="C24").valeurs["ft0_k_mpa"], 14)
