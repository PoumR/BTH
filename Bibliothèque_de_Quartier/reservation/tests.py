from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from catalogue.models import Genre, Livre
from .models import Reservation
from django.test import TestCase, override_settings
from users.models import Emprunteur


class ReservationsTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.genre = Genre.objects.create(nom="Roman")
        cls.livre = Livre.objects.create(titre="Test", auteur="Autrice", annee=2020, resume="Résumé", exemplaires=1, isbn="9780000000001", genre=cls.genre)
        User = get_user_model()
        cls.adherent = User.objects.create_user(email="adherent@test.fr", password="secret-12345", role="adhérent", numero_adherent="BIB-9991", nom="Test", prenom="Alice")
        cls.gestionnaire = User.objects.create_user(email="gestion@test.fr", password="secret-12345", role="gestionnaire", numero_adherent="BIB-9992", nom="Test", prenom="Bob")

    def test_reservation_login_required(self):
        response = self.client.post(reverse("reservation:reserver_livre", args=[self.livre.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Reservation.objects.count(), 0)

    def test_reservation_capacity(self):
        self.client.force_login(self.adherent)
        url = reverse("reservation:reserver_livre", args=[self.livre.pk])
        self.client.post(url)
        self.client.post(url)
        self.assertEqual(Reservation.objects.count(), 1)

    def test_only_manager_can_manage(self):
        url = reverse("reservation:gestion")
        self.client.force_login(self.adherent)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.client.force_login(self.gestionnaire)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_cancel_allowed(self):
        r = Reservation.objects.create(emprunteur=self.adherent, livre=self.livre)
        self.client.force_login(self.adherent)
        self.client.post(reverse("reservation:annuler_reservation", args=[r.pk]))
        r.refresh_from_db()
        self.assertEqual(r.etat, Reservation.Etat.ANNULEE)

@override_settings(
    ALLOWED_HOSTS=["testserver", "localhost", "127.0.0.1"]
)
class PermissionsReservationsTests(TestCase):
    """
    Vérifie les autorisations des pages de réservations.

    Chaque test utilise la base temporaire créée par Django.
    """

    def setUp(self):
        """Prépare un adhérent et un gestionnaire de test."""

        self.adherent = Emprunteur.objects.create(
            email="adherent-test@exemple.fr",
            prenom="Adhérent",
            nom="Test",
            role=Emprunteur.Roles.ADHERENT,
        )

        self.gestionnaire = Emprunteur.objects.create(
            email="gestionnaire-test@exemple.fr",
            prenom="Gestionnaire",
            nom="Test",
            role=Emprunteur.Roles.GESTIONNAIRE,
        )

    def test_t10_anonyme_redirige_vers_connexion(self):
        """
        Un visiteur non connecté doit être redirigé
        lorsqu'il souhaite consulter ses réservations.
        """
        reponse = self.client.get("/mes-demandes/")

        self.assertEqual(reponse.status_code, 302)

    def test_t11_adherent_refuse_sur_gestion(self):
        """
        Un adhérent connecté ne possède pas le droit
        d'accéder à la gestion des réservations.
        """
        self.client.force_login(self.adherent)

        reponse = self.client.get("/gestion/")

        self.assertEqual(reponse.status_code, 403)

    def test_gestionnaire_autorise_sur_gestion(self):
        """
        Un gestionnaire connecté peut accéder
        à la page de gestion des réservations.
        """
        self.client.force_login(self.gestionnaire)

        reponse = self.client.get("/gestion/")

        self.assertEqual(reponse.status_code, 200)



class TransitionsReservationTests(TestCase):
    """Vérifie les changements d'état autorisés par le brief."""

    def setUp(self):
        """Crée une réservation indépendante des données CSV."""

        self.adherent = Emprunteur.objects.create(
            email="adherent-transition@exemple.fr",
            prenom="Test",
            nom="Adhérent",
            role=Emprunteur.Roles.ADHERENT,
        )

        self.genre = Genre.objects.create(nom="Test transitions")

        self.livre = Livre.objects.create(
            titre="Livre de test",
            auteur="Auteur test",
            annee=2026,
            genre=self.genre,
            resume="Livre créé pour vérifier les transitions.",
            exemplaires=3,
            isbn="9781234567897",
        )

        self.reservation = Reservation.objects.create(
            emprunteur=self.adherent,
            livre=self.livre,
        )

    def test_parcours_complet_gestionnaire(self):
        """
        Vérifie le parcours obligatoire :
        en_attente -> prete -> empruntee -> rendue.
        """
        parcours = [
            Reservation.Etat.PRETE,
            Reservation.Etat.EMPRUNTEE,
            Reservation.Etat.RENDUE,
        ]

        for nouvel_etat in parcours:
            self.reservation.changer_etat(
                nouvel_etat,
                gestionnaire=True,
            )

            self.reservation.refresh_from_db()
            self.assertEqual(self.reservation.etat, nouvel_etat)

    def test_emprunt_ne_peut_pas_etre_annule(self):
        """Une réservation empruntée ne peut plus être annulée."""

        self.reservation.etat = Reservation.Etat.EMPRUNTEE
        self.reservation.save()

        with self.assertRaises(ValueError):
            self.reservation.changer_etat(
                Reservation.Etat.ANNULEE,
                gestionnaire=True,
            )

        self.reservation.refresh_from_db()
        self.assertEqual(
            self.reservation.etat,
            Reservation.Etat.EMPRUNTEE,
        )

    def test_etat_final_ne_peut_plus_changer(self):
        """Une réservation rendue ne peut plus changer d'état."""

        self.reservation.etat = Reservation.Etat.RENDUE
        self.reservation.save()

        with self.assertRaises(ValueError):
            self.reservation.changer_etat(
                Reservation.Etat.PRETE,
                gestionnaire=True,
            )

class GestionReservationsSecuriteTests(TestCase):
    """Vérifie les permissions lors du traitement des réservations."""

    def setUp(self):
        """Prépare les utilisateurs, le livre et la réservation de test."""

        self.adherent = Emprunteur.objects.create(
            email="lecteur-t09@exemple.fr",
            prenom="Lecteur",
            nom="Test",
            role=Emprunteur.Roles.ADHERENT,
        )

        self.gestionnaire = Emprunteur.objects.create(
            email="gestionnaire-t09@exemple.fr",
            prenom="Agent",
            nom="Test",
            role=Emprunteur.Roles.GESTIONNAIRE,
        )

        genre = Genre.objects.create(nom="Genre T09")

        livre = Livre.objects.create(
            titre="Livre de vérification T09",
            auteur="Auteur Test",
            annee=2026,
            genre=genre,
            resume="Livre destiné aux tests de permissions.",
            exemplaires=2,
            isbn="9781234567897",
        )

        self.reservation = Reservation.objects.create(
            emprunteur=self.adherent,
            livre=livre,
        )

        self.url = reverse(
            "reservation:changer_etat",
            args=[self.reservation.pk],
        )

    def test_adherent_ne_peut_pas_modifier_etat(self):
        """Un adhérent reçoit HTTP 403 en tentant une action gestionnaire."""

        self.client.force_login(self.adherent)

        reponse = self.client.post(
            self.url,
            {"etat": Reservation.Etat.PRETE},
        )

        self.assertEqual(reponse.status_code, 403)

        # Vérification essentielle : la base n'a pas été modifiée.
        self.reservation.refresh_from_db()
        self.assertEqual(
            self.reservation.etat,
            Reservation.Etat.EN_ATTENTE,
        )

    def test_gestionnaire_peut_modifier_etat(self):
        """Un gestionnaire peut effectuer une transition autorisée."""

        self.client.force_login(self.gestionnaire)

        reponse = self.client.post(
            self.url,
            {"etat": Reservation.Etat.PRETE},
        )

        self.assertEqual(reponse.status_code, 302)

        self.reservation.refresh_from_db()
        self.assertEqual(
            self.reservation.etat,
            Reservation.Etat.PRETE,
        )

    def test_gestionnaire_ne_peut_pas_forcer_transition(self):
        """Une transition interdite est refusée, même par un gestionnaire."""

        self.client.force_login(self.gestionnaire)

        # Passage direct de « En attente » à « Rendue » : interdit.
        self.client.post(
            self.url,
            {"etat": Reservation.Etat.RENDUE},
        )

        self.reservation.refresh_from_db()
        self.assertEqual(
            self.reservation.etat,
            Reservation.Etat.EN_ATTENTE,
        )
