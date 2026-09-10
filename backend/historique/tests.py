from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from calcul.models import AbaqueDonnee
from calcul.signals import calcul_effectue
from catalogue.models import Abaque, Categorie

from .models import HistoriqueConsultation

Utilisateur = get_user_model()


def creer_abaque(**kwargs):
    categorie, _ = Categorie.objects.get_or_create(slug="beton-arme-test", defaults={"nom": "Béton armé test"})
    kwargs.setdefault("nom", "Classes de béton (test)")
    kwargs.setdefault("slug", "classes-beton-test")
    kwargs.setdefault("type_interaction", Abaque.TypeInteraction.VALEUR_DERIVEE)
    return Abaque.objects.create(categorie=categorie, **kwargs)


class HistoriqueConsultationModelTests(APITestCase):
    def test_suppression_logique_masque_du_manager_par_defaut(self):
        utilisateur = Utilisateur.objects.create_user(email="etu@example.com", password="motdepasse123")
        abaque = creer_abaque()
        entree = HistoriqueConsultation.objects.create(utilisateur=utilisateur, abaque=abaque)

        entree.supprimer()

        self.assertFalse(HistoriqueConsultation.objects.filter(id=entree.id).exists())
        self.assertTrue(HistoriqueConsultation.tous_les_objets.filter(id=entree.id).exists())


class SignalAutoLogTests(APITestCase):
    def setUp(self):
        self.utilisateur = Utilisateur.objects.create_user(email="etu@example.com", password="motdepasse123")
        self.abaque = creer_abaque()

    def test_utilisateur_authentifie_journalise_une_entree(self):
        calcul_effectue.send(sender=None, abaque=self.abaque, utilisateur=self.utilisateur)

        self.assertEqual(HistoriqueConsultation.objects.filter(utilisateur=self.utilisateur).count(), 1)

    def test_utilisateur_anonyme_ne_journalise_rien(self):
        calcul_effectue.send(sender=None, abaque=self.abaque, utilisateur=None)

        self.assertEqual(HistoriqueConsultation.objects.count(), 0)


class CalculerViewIntegrationTests(APITestCase):
    def setUp(self):
        self.utilisateur = Utilisateur.objects.create_user(email="etu@example.com", password="motdepasse123")
        self.abaque = creer_abaque()
        AbaqueDonnee.objects.create(abaque=self.abaque, cle="C25/30", valeurs={"fck": 25})

    def test_calcul_authentifie_cree_une_entree_historique(self):
        self.client.force_authenticate(self.utilisateur)
        response = self.client.post(
            reverse("abaque-calculer", args=[self.abaque.slug]), {"cle": "C25/30"}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(HistoriqueConsultation.objects.filter(utilisateur=self.utilisateur).count(), 1)

    def test_calcul_anonyme_ne_cree_pas_d_entree(self):
        response = self.client.post(
            reverse("abaque-calculer", args=[self.abaque.slug]), {"cle": "C25/30"}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(HistoriqueConsultation.objects.count(), 0)


class HistoriqueEndpointTests(APITestCase):
    def setUp(self):
        self.moi = Utilisateur.objects.create_user(email="moi@example.com", password="motdepasse123")
        self.autre = Utilisateur.objects.create_user(email="autre@example.com", password="motdepasse123")
        self.abaque = creer_abaque()
        self.entree = HistoriqueConsultation.objects.create(utilisateur=self.moi, abaque=self.abaque)
        HistoriqueConsultation.objects.create(utilisateur=self.autre, abaque=self.abaque)

    def test_liste_refusee_a_un_anonyme(self):
        response = self.client.get(reverse("historique-list"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_liste_ne_retourne_que_ses_propres_entrees(self):
        self.client.force_authenticate(self.moi)
        response = self.client.get(reverse("historique-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["id"], str(self.entree.id))

    def test_delete_par_le_proprietaire_est_une_suppression_logique(self):
        self.client.force_authenticate(self.moi)
        response = self.client.delete(reverse("historique-detail", args=[self.entree.id]))

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.entree.refresh_from_db()
        self.assertFalse(self.entree.est_actif)

    def test_delete_refuse_sur_l_entree_d_un_autre_utilisateur(self):
        autre_entree = HistoriqueConsultation.objects.get(utilisateur=self.autre)
        self.client.force_authenticate(self.moi)
        response = self.client.delete(reverse("historique-detail", args=[autre_entree.id]))

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
