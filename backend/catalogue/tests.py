from django.contrib.auth import get_user_model
from django.db.models import RestrictedError
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Abaque, Categorie
from .recherche import normaliser, texte_recherche

Utilisateur = get_user_model()


def creer_categorie(**kwargs):
    # Slugs distincts de toute donnée seedée par migration (calcul
    # 0002/0003) pour ne jamais entrer en collision avec elle.
    kwargs.setdefault("nom", "Catégorie test")
    kwargs.setdefault("slug", "categorie-test")
    return Categorie.objects.create(**kwargs)


def creer_abaque(categorie, **kwargs):
    kwargs.setdefault("nom", "Abaque test")
    kwargs.setdefault("slug", "abaque-test")
    kwargs.setdefault("type_interaction", Abaque.TypeInteraction.INTERPOLATION)
    return Abaque.objects.create(categorie=categorie, **kwargs)


class CategorieModelTests(APITestCase):
    def test_suppression_logique_masque_du_manager_par_defaut(self):
        categorie = creer_categorie()
        categorie.supprimer()

        self.assertFalse(Categorie.objects.filter(id=categorie.id).exists())
        self.assertTrue(Categorie.tous_les_objets.filter(id=categorie.id).exists())


class CategorieEndpointTests(APITestCase):
    def setUp(self):
        self.admin = Utilisateur.objects.create_superuser(email="admin@example.com", password="motdepasse123")
        self.etudiant = Utilisateur.objects.create_user(email="etu@example.com", password="motdepasse123")

    def test_liste_publique_exclut_les_inactives(self):
        active = creer_categorie()
        inactive = creer_categorie(nom="Bois test", slug="bois-test")
        inactive.supprimer()

        response = self.client.get(reverse("categorie-list-create"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        slugs = [c["slug"] for c in response.data]
        self.assertIn(active.slug, slugs)
        self.assertNotIn(inactive.slug, slugs)

    def test_creation_refusee_a_un_anonyme(self):
        response = self.client.post(reverse("categorie-list-create"), {"nom": "Acier", "slug": "acier"})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_creation_refusee_a_un_etudiant(self):
        self.client.force_authenticate(self.etudiant)
        response = self.client.post(reverse("categorie-list-create"), {"nom": "Acier", "slug": "acier"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_creation_autorisee_a_un_admin(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post(reverse("categorie-list-create"), {"nom": "Verre", "slug": "verre"})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_pas_de_retrieve_sur_le_detail(self):
        categorie = creer_categorie()
        response = self.client.get(reverse("categorie-detail", args=[categorie.slug]))
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_patch_par_un_admin(self):
        categorie = creer_categorie()
        self.client.force_authenticate(self.admin)
        response = self.client.patch(reverse("categorie-detail", args=[categorie.slug]), {"ordre_affichage": 5})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        categorie.refresh_from_db()
        self.assertEqual(categorie.ordre_affichage, 5)

    def test_delete_par_un_admin_est_une_suppression_logique(self):
        categorie = creer_categorie()
        self.client.force_authenticate(self.admin)
        response = self.client.delete(reverse("categorie-detail", args=[categorie.slug]))

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        categorie.refresh_from_db()
        self.assertFalse(categorie.est_actif)


class AbaqueEndpointTests(APITestCase):
    def setUp(self):
        self.admin = Utilisateur.objects.create_superuser(email="admin@example.com", password="motdepasse123")
        self.categorie = creer_categorie()
        self.abaque = creer_abaque(self.categorie)

    def test_liste_publique(self):
        response = self.client.get(reverse("abaque-list-create"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn(self.abaque.slug, [a["slug"] for a in response.data])

    def test_filtre_q_sur_le_nom(self):
        # "Zanzibar" : terme sans rapport avec les noms d'abaques réels
        # (seedés par migration), pour ne jamais matcher qu'une entrée.
        creer_abaque(self.categorie, nom="Poutre Zanzibar", slug="poutre-zanzibar")

        response = self.client.get(reverse("abaque-list-create"), {"q": "zanzibar"})

        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["slug"], "poutre-zanzibar")

    def test_filtre_categorie(self):
        autre_categorie = creer_categorie(nom="Bois test", slug="bois-test")
        creer_abaque(autre_categorie, nom="Classes de bois EN 338 test", slug="classes-bois-test")

        response = self.client.get(reverse("abaque-list-create"), {"categorie": "bois-test"})

        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["slug"], "classes-bois-test")

    def test_detail_public_par_slug(self):
        response = self.client.get(reverse("abaque-detail", args=[self.abaque.slug]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["nom"], self.abaque.nom)
        self.assertEqual(response.data["categorie_nom"], self.categorie.nom)

    def test_creation_refusee_a_un_anonyme(self):
        payload = {
            "categorie": self.categorie.slug,
            "nom": "Terzaghi",
            "slug": "terzaghi",
            "type_interaction": Abaque.TypeInteraction.INTERPOLATION,
        }
        response = self.client.post(reverse("abaque-list-create"), payload)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_creation_autorisee_a_un_admin(self):
        self.client.force_authenticate(self.admin)
        payload = {
            "categorie": self.categorie.slug,
            "nom": "Nouvel abaque",
            "slug": "nouvel-abaque",
            "type_interaction": Abaque.TypeInteraction.INTERPOLATION,
        }
        response = self.client.post(reverse("abaque-list-create"), payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_put_non_supporte(self):
        self.client.force_authenticate(self.admin)
        response = self.client.put(reverse("abaque-detail", args=[self.abaque.slug]), {"nom": "X"})
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_delete_par_un_admin_est_une_suppression_logique(self):
        self.client.force_authenticate(self.admin)
        response = self.client.delete(reverse("abaque-detail", args=[self.abaque.slug]))

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.abaque.refresh_from_db()
        self.assertFalse(self.abaque.est_actif)

    def test_categorie_non_supprimable_si_reference_par_un_abaque(self):
        with self.assertRaises(RestrictedError):
            self.categorie.delete()


# AB-005 : ?q= insensible aux accents et à la casse, sur le nom et la norme.
class AbaqueRechercheTests(APITestCase):

    def setUp(self):
        self.categorie = creer_categorie()
        # Termes absents des abaques seedés par migration, pour ne matcher qu'une entrée.
        creer_abaque(
            self.categorie,
            nom="Abaque Écrouissage Zéphyr",
            slug="ecrouissage-zephyr",
            reference_normative="NF EN 9999-1 Tâble Ω",
        )

    def rechercher(self, q):
        response = self.client.get(reverse("abaque-list-create"), {"q": q})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        return [a["slug"] for a in response.data]

    def test_terme_sans_accent_trouve_un_nom_accentue(self):
        self.assertEqual(self.rechercher("zephyr"), ["ecrouissage-zephyr"])

    def test_terme_en_majuscules_accentuees_trouve_le_nom(self):
        self.assertEqual(self.rechercher("ÉCROUISSAGE"), ["ecrouissage-zephyr"])

    def test_terme_accentue_trouve_un_nom_sans_accent(self):
        creer_abaque(self.categorie, nom="Abaque Wombat", slug="abaque-wombat")
        self.assertEqual(self.rechercher("wômbat"), ["abaque-wombat"])

    def test_recherche_dans_la_reference_normative(self):
        self.assertEqual(self.rechercher("en 9999"), ["ecrouissage-zephyr"])
        self.assertEqual(self.rechercher("TABLE ω"), ["ecrouissage-zephyr"])

    def modifier_en_admin(self, donnees):
        admin = Utilisateur.objects.create_superuser(email="admin@example.com", password="motdepasse123")
        self.client.force_authenticate(admin)
        response = self.client.patch(reverse("abaque-detail", args=["ecrouissage-zephyr"]), donnees)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_modification_du_nom_met_la_recherche_a_jour(self):
        self.modifier_en_admin({"nom": "Abaque Quokka"})

        self.assertEqual(self.rechercher("quokka"), ["ecrouissage-zephyr"])
        self.assertEqual(self.rechercher("zephyr"), [])

    def test_modification_de_la_norme_met_la_recherche_a_jour(self):
        self.modifier_en_admin({"reference_normative": "NF EN 8888"})

        self.assertEqual(self.rechercher("en 8888"), ["ecrouissage-zephyr"])
        self.assertEqual(self.rechercher("9999"), [])

    def test_enregistrement_partiel_du_nom_met_la_recherche_a_jour(self):
        abaque = Abaque.objects.get(slug="ecrouissage-zephyr")
        abaque.nom = "Abaque Pangolin"
        abaque.save(update_fields=["nom"])

        self.assertEqual(self.rechercher("pangolin"), ["ecrouissage-zephyr"])

    def test_abaques_seedes_trouvables_sans_accent(self):
        self.assertIn("classes-beton-ec2", self.rechercher("BETON"))
        self.assertIn("classes-beton-ec2", self.rechercher("1992-1-1"))

    def test_chaque_abaque_en_base_est_trouvable_par_son_nom_et_sa_norme(self):
        # Une migration de seed crée ses abaques sans passer par Abaque.save() :
        # si elle oublie de remplir `recherche`, l'abaque devient introuvable.
        for abaque in Abaque.objects.all():
            with self.subTest(abaque=abaque.slug):
                self.assertEqual(abaque.recherche, texte_recherche(abaque))
                self.assertIn(abaque.slug, self.rechercher(normaliser(abaque.nom).upper()))
                if abaque.reference_normative:
                    self.assertIn(abaque.slug, self.rechercher(normaliser(abaque.reference_normative)))

    def test_plusieurs_mots_trouves_separement_dans_le_nom(self):
        self.assertIn("classes-beton-ec2", self.rechercher("classe de béton"))
        self.assertIn("classes-beton-ec2", self.rechercher("EC2 classes"))

    def test_plusieurs_mots_repartis_entre_nom_et_norme(self):
        self.assertEqual(self.rechercher("zéphyr 9999"), ["ecrouissage-zephyr"])

    def test_chaque_mot_doit_etre_present(self):
        self.assertEqual(self.rechercher("zephyr wombat"), [])

    def test_champ_de_recherche_non_expose(self):
        response = self.client.get(reverse("abaque-detail", args=["ecrouissage-zephyr"]))
        self.assertNotIn("recherche", response.data)
