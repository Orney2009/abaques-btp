from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import SignalementAbaque

Utilisateur = get_user_model()


class SignalementAbaqueModelTests(APITestCase):
    def test_suppression_logique_masque_du_manager_par_defaut(self):
        signalement = SignalementAbaque.objects.create(message="Abaque manquant : X")
        signalement.supprimer()

        self.assertFalse(SignalementAbaque.objects.filter(id=signalement.id).exists())
        self.assertTrue(SignalementAbaque.tous_les_objets.filter(id=signalement.id).exists())


class SignalementCreationTests(APITestCase):
    def test_creation_par_un_anonyme(self):
        response = self.client.post(reverse("signalement-list-create"), {"message": "Abaque manquant : X"})

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        signalement = SignalementAbaque.objects.get()
        self.assertIsNone(signalement.utilisateur)
        self.assertEqual(signalement.statut, SignalementAbaque.Statut.NOUVEAU)

    def test_creation_par_un_utilisateur_connecte_associe_le_compte(self):
        utilisateur = Utilisateur.objects.create_user(email="etu@example.com", password="motdepasse123")
        self.client.force_authenticate(utilisateur)

        response = self.client.post(reverse("signalement-list-create"), {"message": "Abaque manquant : X"})

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        signalement = SignalementAbaque.objects.get()
        self.assertEqual(signalement.utilisateur, utilisateur)

    def test_message_vide_refuse(self):
        response = self.client.post(reverse("signalement-list-create"), {"message": ""})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class SignalementListeTests(APITestCase):
    def setUp(self):
        self.admin = Utilisateur.objects.create_superuser(email="admin@example.com", password="motdepasse123")
        self.etudiant = Utilisateur.objects.create_user(email="etu@example.com", password="motdepasse123")
        SignalementAbaque.objects.create(message="Abaque manquant : X")

    def test_liste_refusee_a_un_anonyme(self):
        response = self.client.get(reverse("signalement-list-create"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_liste_refusee_a_un_etudiant(self):
        self.client.force_authenticate(self.etudiant)
        response = self.client.get(reverse("signalement-list-create"))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_liste_autorisee_a_un_admin(self):
        self.client.force_authenticate(self.admin)
        response = self.client.get(reverse("signalement-list-create"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["message"], "Abaque manquant : X")


class SignalementDetailTests(APITestCase):
    def setUp(self):
        self.admin = Utilisateur.objects.create_superuser(email="admin@example.com", password="motdepasse123")
        self.etudiant = Utilisateur.objects.create_user(email="etu@example.com", password="motdepasse123")
        self.signalement = SignalementAbaque.objects.create(message="Abaque manquant : X")

    def test_patch_statut_par_un_admin(self):
        self.client.force_authenticate(self.admin)
        response = self.client.patch(
            reverse("signalement-detail", args=[self.signalement.id]), {"statut": "traite"}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.signalement.refresh_from_db()
        self.assertEqual(self.signalement.statut, SignalementAbaque.Statut.TRAITE)

    def test_patch_message_est_ignore(self):
        self.client.force_authenticate(self.admin)
        self.client.patch(
            reverse("signalement-detail", args=[self.signalement.id]),
            {"statut": "traite", "message": "Réécrit"},
        )

        self.signalement.refresh_from_db()
        self.assertEqual(self.signalement.message, "Abaque manquant : X")

    def test_patch_refuse_a_un_etudiant(self):
        self.client.force_authenticate(self.etudiant)
        response = self.client.patch(
            reverse("signalement-detail", args=[self.signalement.id]), {"statut": "traite"}
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_non_supporte(self):
        self.client.force_authenticate(self.admin)
        response = self.client.delete(reverse("signalement-detail", args=[self.signalement.id]))
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
