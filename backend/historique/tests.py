from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase
from django.utils import timezone
from django.utils.dateparse import parse_datetime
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

    def calculer(self):
        return self.client.post(reverse("abaque-calculer", args=[self.abaque.slug]), {"cle": "C25/30"}, format="json")

    def test_deux_calculs_sur_le_meme_abaque_donnent_une_seule_entree(self):
        self.client.force_authenticate(self.utilisateur)
        self.calculer()
        premiere = self.client.get(reverse("historique-list")).data["results"][0]

        self.calculer()

        response = self.client.get(reverse("historique-list"))
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["id"], premiere["id"])
        self.assertGreater(
            parse_datetime(response.data["results"][0]["consulte_le"]), parse_datetime(premiere["consulte_le"])
        )

    def test_un_nouveau_calcul_remonte_l_abaque_en_tete_de_liste(self):
        autre_abaque = creer_abaque(nom="Autre abaque (test)", slug="autre-abaque-test")
        AbaqueDonnee.objects.create(abaque=autre_abaque, cle="C25/30", valeurs={"fck": 25})
        self.client.force_authenticate(self.utilisateur)
        self.calculer()
        self.client.post(reverse("abaque-calculer", args=[autre_abaque.slug]), {"cle": "C25/30"}, format="json")

        self.calculer()

        slugs = [e["abaque"]["slug"] for e in self.client.get(reverse("historique-list")).data["results"]]
        self.assertEqual(slugs, [self.abaque.slug, autre_abaque.slug])

    def test_entree_supprimee_reapparait_au_calcul_suivant(self):
        self.client.force_authenticate(self.utilisateur)
        self.calculer()
        entree_id = self.client.get(reverse("historique-list")).data["results"][0]["id"]
        self.assertEqual(
            self.client.delete(reverse("historique-detail", args=[entree_id])).status_code,
            status.HTTP_204_NO_CONTENT,
        )
        self.assertEqual(self.client.get(reverse("historique-list")).data["count"], 0)

        self.calculer()

        self.assertEqual(self.client.get(reverse("historique-list")).data["count"], 1)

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


class MigrationFusionDoublonsTests(TransactionTestCase):
    avant = [("historique", "0001_initial")]
    apres = [("historique", "0002_unique_utilisateur_abaque")]

    def setUp(self):
        executor = MigrationExecutor(connection)
        executor.migrate(self.avant)
        self.apps = executor.loader.project_state(self.avant).apps

    def tearDown(self):
        executor = MigrationExecutor(connection)
        executor.loader.build_graph()
        executor.migrate(executor.loader.graph.leaf_nodes())

    def migrer(self):
        executor = MigrationExecutor(connection)
        executor.loader.build_graph()
        executor.migrate(self.apres)
        return executor.loader.project_state(self.apres).apps.get_model("historique", "HistoriqueConsultation")

    def creer_entree(self, utilisateur, abaque, il_y_a, est_actif=True):
        Historique = self.apps.get_model("historique", "HistoriqueConsultation")
        entree = Historique.objects.create(utilisateur_id=utilisateur.id, abaque_id=abaque.id, est_actif=est_actif)
        # consulte_le est en auto_now_add avant la migration : seul un UPDATE peut le fixer.
        Historique.objects.filter(id=entree.id).update(consulte_le=timezone.now() - il_y_a)
        return entree.id

    def test_garde_l_entree_visible_la_plus_recente_par_couple(self):
        Utilisateur_ = self.apps.get_model("comptes", Utilisateur._meta.model_name)
        Categorie_ = self.apps.get_model("catalogue", "Categorie")
        Abaque_ = self.apps.get_model("catalogue", "Abaque")
        moi = Utilisateur_.objects.create(email="moi@example.com", password="x")
        autre = Utilisateur_.objects.create(email="autre@example.com", password="x")
        categorie = Categorie_.objects.create(nom="Cat", slug="cat-migration")
        abaque = Abaque_.objects.create(
            categorie=categorie, nom="A", slug="a-migration", type_interaction="valeur_derivee"
        )
        self.creer_entree(moi, abaque, timedelta(days=3))
        plus_recente = self.creer_entree(moi, abaque, timedelta(days=1))
        self.creer_entree(moi, abaque, timedelta(hours=1), est_actif=False)
        self.creer_entree(autre, abaque, timedelta(days=4), est_actif=False)
        supprimee_la_plus_recente = self.creer_entree(autre, abaque, timedelta(days=2), est_actif=False)

        Historique = self.migrer()

        self.assertEqual(
            set(Historique.objects.values_list("id", flat=True)), {plus_recente, supprimee_la_plus_recente}
        )
