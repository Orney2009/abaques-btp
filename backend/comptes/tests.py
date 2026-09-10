from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIRequestFactory, APITestCase

from .permissions import EstAdmin

Utilisateur = get_user_model()


class UtilisateurManagerTests(APITestCase):
    def test_create_user_hache_le_mot_de_passe_et_a_le_role_par_defaut(self):
        utilisateur = Utilisateur.objects.create_user(email="etu@example.com", password="motdepasse123")

        self.assertNotEqual(utilisateur.password, "motdepasse123")
        self.assertTrue(utilisateur.check_password("motdepasse123"))
        self.assertEqual(utilisateur.role, Utilisateur.Role.ETUDIANT)
        self.assertTrue(utilisateur.is_active)
        self.assertFalse(utilisateur.is_staff)

    def test_create_superuser_a_le_role_admin(self):
        admin = Utilisateur.objects.create_superuser(email="admin@example.com", password="motdepasse123")

        self.assertEqual(admin.role, Utilisateur.Role.ADMIN)
        self.assertTrue(admin.is_staff)

    def test_compte_desactive_n_est_pas_actif(self):
        utilisateur = Utilisateur.objects.create_user(email="etu2@example.com", password="motdepasse123")
        utilisateur.est_actif = False
        utilisateur.save(update_fields=["est_actif"])

        self.assertFalse(utilisateur.is_active)


class InscriptionViewTests(APITestCase):
    def test_inscription_cree_un_compte_etudiant(self):
        url = reverse("auth-register")
        response = self.client.post(url, {"email": "nouveau@example.com", "password": "motdepasse123"})

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Utilisateur.objects.filter(email="nouveau@example.com").exists())
        self.assertNotIn("password", response.data)

    def test_inscription_rejette_un_mot_de_passe_trop_faible(self):
        url = reverse("auth-register")
        response = self.client.post(url, {"email": "faible@example.com", "password": "123"})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(Utilisateur.objects.filter(email="faible@example.com").exists())

    def test_inscription_rejette_un_email_deja_utilise(self):
        Utilisateur.objects.create_user(email="existe@example.com", password="motdepasse123")
        url = reverse("auth-register")
        response = self.client.post(url, {"email": "existe@example.com", "password": "autremotdepasse"})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ConnexionViewTests(APITestCase):
    def setUp(self):
        self.utilisateur = Utilisateur.objects.create_user(email="etu@example.com", password="motdepasse123")

    def test_connexion_retourne_access_et_refresh(self):
        url = reverse("token-obtain-pair")
        response = self.client.post(url, {"email": "etu@example.com", "password": "motdepasse123"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_connexion_refuse_un_mauvais_mot_de_passe(self):
        url = reverse("token-obtain-pair")
        response = self.client.post(url, {"email": "etu@example.com", "password": "mauvais"})

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_retourne_un_nouveau_access_token(self):
        token_url = reverse("token-obtain-pair")
        tokens = self.client.post(token_url, {"email": "etu@example.com", "password": "motdepasse123"}).data

        refresh_url = reverse("token-refresh")
        response = self.client.post(refresh_url, {"refresh": tokens["refresh"]})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)

    def test_refresh_avec_utilisateur_supprime_retourne_401_sans_planter(self):
        token_url = reverse("token-obtain-pair")
        tokens = self.client.post(token_url, {"email": "etu@example.com", "password": "motdepasse123"}).data
        self.utilisateur.delete()

        refresh_url = reverse("token-refresh")
        response = self.client.post(refresh_url, {"refresh": tokens["refresh"]})

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class EstAdminPermissionTests(APITestCase):
    def setUp(self):
        self.permission = EstAdmin()
        self.factory = APIRequestFactory()
        self.etudiant = Utilisateur.objects.create_user(email="etu@example.com", password="motdepasse123")
        self.admin = Utilisateur.objects.create_superuser(email="admin@example.com", password="motdepasse123")

    def _request(self, user):
        request = self.factory.get("/")
        request.user = user
        return request

    def test_refuse_un_etudiant(self):
        self.assertFalse(self.permission.has_permission(self._request(self.etudiant), None))

    def test_autorise_un_admin(self):
        self.assertTrue(self.permission.has_permission(self._request(self.admin), None))

    def test_refuse_un_anonyme(self):
        self.assertFalse(self.permission.has_permission(self._request(AnonymousUser()), None))
