from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.test import APITestCase

from catalogue.models import Abaque, Categorie

from .exceptions import MESSAGE_VALIDATION, gestionnaire_exceptions

Utilisateur = get_user_model()


def creer_abaque_terzaghi():
    # Slugs distincts des abaques seedés par migration (calcul 0002/0003).
    categorie, _ = Categorie.objects.get_or_create(slug="sols-test-core", defaults={"nom": "Sols test core"})
    return Abaque.objects.create(
        categorie=categorie,
        nom="Terzaghi (test core)",
        slug="terzaghi-test-core",
        type_interaction=Abaque.TypeInteraction.INTERPOLATION,
        slug_calcul="terzaghi",
    )


# DTS §6.1 : toute erreur de l'API a la forme { "error": { "code", "message", "details" } }.
class EnveloppeErreurTests(APITestCase):
    # Le throttling de /auth/token/ compte les essais dans le cache : sans
    # remise à zéro, un test hériterait des essais d'un autre.
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def assertEnveloppe(self, response, statut, code):
        self.assertEqual(response.status_code, statut)
        self.assertEqual(set(response.data), {"error"})
        erreur = response.data["error"]
        self.assertEqual(set(erreur), {"code", "message", "details"})
        self.assertEqual(erreur["code"], code)
        self.assertIsInstance(erreur["message"], str)
        self.assertTrue(erreur["message"])
        self.assertIsInstance(erreur["details"], dict)
        return erreur

    def test_validation_donne_les_erreurs_par_champ_dans_details(self):
        response = self.client.post(reverse("auth-register"), {"email": "pas-un-email"}, format="json")

        erreur = self.assertEnveloppe(response, status.HTTP_400_BAD_REQUEST, "validation_error")
        self.assertIn("email", erreur["details"])
        self.assertIn("password", erreur["details"])

    def test_route_protegee_sans_token(self):
        response = self.client.get(reverse("historique-list"))

        self.assertEnveloppe(response, status.HTTP_401_UNAUTHORIZED, "not_authenticated")

    def test_token_invalide(self):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer nimportequoi")

        response = self.client.get(reverse("historique-list"))

        self.assertEnveloppe(response, status.HTTP_401_UNAUTHORIZED, "token_not_valid")

    def test_refresh_token_invalide(self):
        response = self.client.post(reverse("token-refresh"), {"refresh": "nimportequoi"}, format="json")

        self.assertEnveloppe(response, status.HTTP_401_UNAUTHORIZED, "token_not_valid")

    def test_identifiants_incorrects(self):
        response = self.client.post(
            reverse("token-obtain-pair"), {"email": "inconnu@example.com", "password": "mauvais"}, format="json"
        )

        self.assertEnveloppe(response, status.HTTP_401_UNAUTHORIZED, "authentication_failed")

    def test_methode_non_autorisee(self):
        response = self.client.get(reverse("auth-register"))

        self.assertEnveloppe(response, status.HTTP_405_METHOD_NOT_ALLOWED, "method_not_allowed")

    def test_json_mal_forme(self):
        response = self.client.post(reverse("auth-register"), "{pas du json", content_type="application/json")

        self.assertEnveloppe(response, status.HTTP_400_BAD_REQUEST, "parse_error")

    def test_ressource_introuvable(self):
        response = self.client.get(reverse("abaque-detail", args=["n-existe-pas"]))

        self.assertEnveloppe(response, status.HTTP_404_NOT_FOUND, "not_found")

    def test_action_reservee_aux_admins(self):
        etudiant = Utilisateur.objects.create_user(email="etu@example.com", password="motdepasse123")
        self.client.force_authenticate(etudiant)

        response = self.client.post(reverse("categorie-list-create"), {"nom": "X"}, format="json")

        self.assertEnveloppe(response, status.HTTP_403_FORBIDDEN, "permission_denied")

    def test_trop_de_tentatives_de_connexion(self):
        identifiants = {"email": "inconnu@example.com", "password": "mauvais"}
        # 5 = limite "auth-token": "5/min" de config/settings.py.
        for _ in range(5):
            self.client.post(reverse("token-obtain-pair"), identifiants, format="json")

        response = self.client.post(reverse("token-obtain-pair"), identifiants, format="json")

        self.assertEnveloppe(response, status.HTTP_429_TOO_MANY_REQUESTS, "throttled")

    def test_calcul_impossible_garde_le_message_de_la_formule(self):
        abaque = creer_abaque_terzaghi()

        response = self.client.post(reverse("abaque-calculer", args=[abaque.slug]), {"phi": 95}, format="json")

        erreur = self.assertEnveloppe(response, status.HTTP_400_BAD_REQUEST, "calcul_impossible")
        self.assertIn("φ'", erreur["message"])


class ErreurHorsDrfTests(APITestCase):
    # AB-002 : erreurs levées par Django avant toute vue DRF.

    def test_url_inconnue_sous_api(self):
        response = self.client.get("/api/v1/n-existe-pas/")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        erreur = response.json()["error"]
        self.assertEqual(erreur["code"], "not_found")
        self.assertTrue(erreur["message"])
        self.assertEqual(erreur["details"], {})

    def test_url_inconnue_sous_api_deployee_dans_un_sous_chemin(self):
        response = self.client.get("/api/v1/n-existe-pas/", SCRIPT_NAME="/abaques-btp")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.json()["error"]["code"], "not_found")

    def test_requete_rejetee_avant_la_vue(self):
        with self.assertLogs("django.security.DisallowedHost", "ERROR"):
            response = self.client.get(reverse("categorie-list-create"), HTTP_HOST="hote-inconnu.example")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        erreur = response.json()["error"]
        self.assertEqual(erreur["code"], "bad_request")
        self.assertTrue(erreur["message"])

    def test_hors_api_la_page_django_est_conservee(self):
        response = self.client.get("/n-existe-pas/")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertNotIn("application/json", response["Content-Type"])


class ValidationSansChampTests(TestCase):
    # Aucune vue du projet ne lève encore de ValidationError sous forme de
    # liste : le cas passe par le handler exporté, pas par un endpoint.

    def enveloppe(self, exc):
        return gestionnaire_exceptions(exc, {}).data["error"]

    def test_liste_de_messages(self):
        erreur = self.enveloppe(ValidationError(["Plage invalide.", "Unité inconnue."]))

        self.assertEqual(erreur["code"], "validation_error")
        self.assertEqual(erreur["message"], "Plage invalide. Unité inconnue.")
        self.assertEqual(erreur["details"], {})

    def test_liste_vide_garde_un_message(self):
        erreur = self.enveloppe(ValidationError([]))

        self.assertEqual(erreur["message"], MESSAGE_VALIDATION)

    def test_liste_d_objets_many_true(self):
        erreurs = [{}, {"email": ["Saisissez une adresse e-mail valide."]}]

        erreur = self.enveloppe(ValidationError(erreurs))

        self.assertEqual(erreur["message"], MESSAGE_VALIDATION)
        self.assertEqual(erreur["details"], {"non_field_errors": erreurs})
