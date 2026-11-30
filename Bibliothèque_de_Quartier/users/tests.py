from django.test import TestCase
from datetime import date
from django.conf import settings
from django.core.management import call_command
from django.test import TestCase
from catalogue.models import Genre, Livre
from reservation.models import Reservation
from users.models import Emprunteur


class ImportCSVTests(TestCase):
    """
    Vérifie la fiabilité de l'import des données CSV.

    Django crée une base temporaire pour chaque test :
    la base utilisée par l'application n'est pas modifiée.
    """

    def test_import_repetable_sans_doublons(self):
        """
        Deux importations successives doivent conserver
        le même nombre de livres, comptes et réservations.
        """
        call_command("charger_donnees", verbosity=0)

        premier_resultat = (
            Genre.objects.count(),
            Livre.objects.count(),
            Emprunteur.objects.count(),
            Reservation.objects.count(),
        )

        # On relance exactement le même import.
        call_command("charger_donnees", verbosity=0)

        second_resultat = (
            Genre.objects.count(),
            Livre.objects.count(),
            Emprunteur.objects.count(),
            Reservation.objects.count(),
        )

        self.assertEqual(premier_resultat, second_resultat)
        self.assertEqual(premier_resultat, (12, 300, 20, 60))

        # Vérification des dates historiques du premier emprunt.
        reservation = Reservation.objects.get(pk=1)

        self.assertEqual(
            reservation.date_creation,
            date(2026, 9, 4),
        )
        self.assertEqual(
            reservation.date_modification,
            date(2026, 9, 10),
        )

    def test_import_protege_superadministrateur(self):
        """
        Un superadministrateur ID 1 ne doit pas être
        remplacé par Manon Fontaine, également ID 1
        dans le fichier utilisateurs.csv.
        """
        admin = Emprunteur.objects.create_superuser(
            email="admin-test@exemple.fr",
            password="MotDePasseTestComplexe123!",
            prenom="Admin",
            nom="Test",
            role=Emprunteur.Roles.ADHERENT,
        )

        self.assertEqual(admin.pk, 1)

        call_command("charger_donnees", verbosity=0)

        # L'identité et les privilèges admin sont préservés.
        admin.refresh_from_db()

        self.assertEqual(admin.email, "admin-test@exemple.fr")
        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.is_staff)

        # Manon existe séparément.
        manon = Emprunteur.objects.get(
            email="manon.fontaine@exemple.fr"
        )

        self.assertNotEqual(manon.pk, admin.pk)
        self.assertFalse(manon.is_superuser)

        # La réservation CSV n°3 appartient à Manon,
        # et non à l'administrateur portant l'ID 1.
        reservation = Reservation.objects.get(pk=3)

        self.assertEqual(reservation.emprunteur_id, manon.pk)


class InscriptionSecuriteTests(TestCase):
    """Vérifie les droits attribués lors de l'inscription publique."""

    def test_inscription_impose_role_adherent(self):
        """
        Un visiteur ne peut pas devenir gestionnaire en modifiant
        les données envoyées au formulaire d'inscription.
        """

        reponse = self.client.post(
            "/inscription/",
            {
                "prenom": "Alice",
                "nom": "Test",
                "email": "alice-test@exemple.fr",
                "numero_adherent": "",
                "password1": "MotDePasseTest123!",
                "password2": "MotDePasseTest123!",
                "role": "gestionnaire",  # Tentative de promotion.
                "is_staff": "on",
                "is_superuser": "on",
            },
        )

        # Le compte doit être créé malgré les champs supplémentaires.
        self.assertEqual(reponse.status_code, 302)

        utilisateur = Emprunteur.objects.get(
            email="alice-test@exemple.fr"
        )

        # Les privilèges envoyés par le visiteur sont ignorés.
        self.assertEqual(
            utilisateur.role,
            Emprunteur.Roles.ADHERENT,
        )
        self.assertFalse(utilisateur.is_staff)
        self.assertFalse(utilisateur.is_superuser)

