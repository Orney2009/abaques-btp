from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.db import connection
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import SignalementAbaque
from .serializers import LONGUEUR_MAX_MESSAGE

Utilisateur = get_user_model()


class CacheViderMixin:
    # Le throttling des signalements compte les envois dans le cache : sans
    # remise à zéro, un test hériterait des envois d'un autre.
    def setUp(self):
        super().setUp()
        cache.clear()

    def tearDown(self):
        cache.clear()
        super().tearDown()


class SignalementAbaqueModelTests(APITestCase):
    def test_suppression_logique_masque_du_manager_par_defaut(self):
        signalement = SignalementAbaque.objects.create(message="Abaque manquant : X")
        signalement.supprimer()

        self.assertFalse(SignalementAbaque.objects.filter(id=signalement.id).exists())
        self.assertTrue(SignalementAbaque.tous_les_objets.filter(id=signalement.id).exists())


class SignalementCreationTests(CacheViderMixin, APITestCase):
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

    def test_message_a_la_longueur_maximale_accepte(self):
        response = self.client.post(reverse("signalement-list-create"), {"message": "x" * LONGUEUR_MAX_MESSAGE})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_message_trop_long_refuse_dans_l_enveloppe(self):
        response = self.client.post(reverse("signalement-list-create"), {"message": "x" * (LONGUEUR_MAX_MESSAGE + 1)})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["error"]["code"], "validation_error")
        self.assertIn("message", response.data["error"]["details"])
        self.assertFalse(SignalementAbaque.objects.exists())


class SignalementThrottlingTests(CacheViderMixin, APITestCase):
    def envoyer(self):
        return self.client.post(reverse("signalement-list-create"), {"message": "Abaque manquant : X"})

    def test_au_dela_du_quota_horaire_l_envoi_est_refuse(self):
        for _ in range(5):
            self.assertEqual(self.envoyer().status_code, status.HTTP_201_CREATED)

        response = self.envoyer()

        self.assertEqual(response.status_code, status.HTTP_429_TOO_MANY_REQUESTS)
        self.assertEqual(response.data["error"]["code"], "throttled")
        self.assertEqual(SignalementAbaque.objects.count(), 5)

    def test_le_compteur_est_stocke_en_base(self):
        # AB-004 : en mémoire, chaque worker gunicorn aurait son compteur et
        # un redémarrage de la machine Fly le remettrait à zéro.
        self.envoyer()

        with connection.cursor() as curseur:
            curseur.execute("SELECT COUNT(*) FROM cache_compteurs")
            self.assertEqual(curseur.fetchone()[0], 1)

    def test_un_x_forwarded_for_forge_ne_contourne_pas_le_quota(self):
        # fly-proxy ajoute l'IP réelle du client en fin d'en-tête ; ce qui
        # précède vient du client et peut changer à chaque requête.
        for i in range(5):
            self.client.post(
                reverse("signalement-list-create"),
                {"message": "Abaque manquant : X"},
                HTTP_X_FORWARDED_FOR=f"10.0.0.{i}, 203.0.113.7",
            )

        response = self.client.post(
            reverse("signalement-list-create"),
            {"message": "Abaque manquant : X"},
            HTTP_X_FORWARDED_FOR="10.0.0.99, 203.0.113.7",
        )

        self.assertEqual(response.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    def test_la_liste_admin_n_est_pas_limitee_par_le_quota_des_envois(self):
        admin = Utilisateur.objects.create_superuser(email="admin@example.com", password="motdepasse123")
        self.client.force_authenticate(admin)
        for _ in range(5):
            self.envoyer()
        self.assertEqual(self.envoyer().status_code, status.HTTP_429_TOO_MANY_REQUESTS)

        response = self.client.get(reverse("signalement-list-create"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)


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
