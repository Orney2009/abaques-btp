from django.contrib.auth import get_user_model
from django.db.models import RestrictedError
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Abaque, Categorie

Utilisateur = get_user_model()


def creer_categorie(**kwargs):
    kwargs.setdefault("nom", "Béton armé")
    kwargs.setdefault("slug", "beton-arme")
    return Categorie.objects.create(**kwargs)


def creer_abaque(categorie, **kwargs):
    kwargs.setdefault("nom", "Flambement EC3")
    kwargs.setdefault("slug", "flambement-ec3")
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
        inactive = creer_categorie(nom="Bois", slug="bois")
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
        creer_abaque(self.categorie, nom="Terzaghi", slug="terzaghi")

        response = self.client.get(reverse("abaque-list-create"), {"q": "terza"})

        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["slug"], "terzaghi")

    def test_filtre_categorie(self):
        autre_categorie = creer_categorie(nom="Bois", slug="bois")
        creer_abaque(autre_categorie, nom="Classes de bois EN 338", slug="classes-bois")

        response = self.client.get(reverse("abaque-list-create"), {"categorie": "bois"})

        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["slug"], "classes-bois")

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
            "nom": "Terzaghi",
            "slug": "terzaghi",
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
