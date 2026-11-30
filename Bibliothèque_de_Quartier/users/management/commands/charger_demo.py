
"""
Importation des données CSV de la bibliothèque.

Commande :
    python manage.py charger_demo

Cette commande importe les genres, les livres, les utilisateurs
et les réservations de démonstration.

L'importation est idempotente : relancer la commande ne doit
pas créer de doublons ni écraser les comptes existants.
"""

import csv
from datetime import date
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from catalogue.models import Genre, Livre
from users.models import Emprunteur
from reservation.models import Reservation


class Command(BaseCommand):
    """
    Commande Django chargée d'importer les fichiers CSV.

    Chaque étape est séparée dans une méthode afin de faciliter
    la compréhension, la maintenance et les tests.
    """

    help = "Importe les données CSV sans dupliquer les enregistrements."

    def lire_csv(self, nom_fichier):
        """
        Lit un fichier CSV et retourne ses lignes.

        Args:
            nom_fichier (str): Nom du fichier situé dans DATA_DIR.

        Returns:
            list: Liste de dictionnaires correspondant aux lignes.
        """
        chemin = Path(settings.DATA_DIR) / nom_fichier

        with chemin.open(encoding="utf-8-sig", newline="") as fichier:
            return list(csv.DictReader(fichier))

    def importer_genres(self):
        """
        Importe les genres littéraires.

        Les genres existants sont actualisés grâce à leur
        identifiant CSV, sans créer de doublons.
        """
        for ligne in self.lire_csv("categories.csv"):
            Genre.objects.update_or_create(
                pk=int(ligne["id"]),
                defaults={
                    "nom": ligne["nom"],
                },
            )

    def importer_livres(self):
        """
        Importe les livres du catalogue.

        Les informations des livres existants sont actualisées
        à partir des données du fichier CSV.
        """
        for ligne in self.lire_csv("objets.csv"):
            Livre.objects.update_or_create(
                pk=int(ligne["id"]),
                defaults={
                    "titre": ligne["titre"],
                    "auteur": ligne["auteur"],
                    "annee": int(ligne["annee"]),
                    "genre_id": int(ligne["categorie_id"]),
                    "resume": ligne["resume"],
                    "exemplaires": int(ligne["exemplaires"]),
                    "isbn": ligne["isbn"],
                },
            )

    def importer_utilisateurs(self):
        """
        Importe les utilisateurs sans modifier les comptes existants.

        Contrairement aux livres, les utilisateurs sont identifiés
        par leur adresse e-mail et non par leur identifiant CSV.

        Cette méthode retourne une correspondance entre les IDs
        du fichier CSV et les IDs réellement attribués par SQLite.

        Returns:
            dict: Correspondance ID CSV -> ID utilisateur SQLite.
        """
        correspondances = {}

        for ligne in self.lire_csv("utilisateurs.csv"):

            email = ligne["email"].strip()
            numero = ligne["numero_adherent"].strip() or None

            # Le rôle provient du CSV uniquement lors
            # de la création initiale du compte.
            role = (
                Emprunteur.Roles.GESTIONNAIRE
                if ligne["role"] == "gestionnaire"
                else Emprunteur.Roles.ADHERENT
            )

            # Vérification de l'unicité du numéro d'adhérent.
            # Un numéro déjà attribué à un autre compte
            # ne doit pas être réutilisé.
            if numero and Emprunteur.objects.filter(
                numero_adherent=numero
            ).exclude(email=email).exists():
                raise CommandError(
                    f"Numéro d'adhérent déjà utilisé : {numero}"
                )

            # get_or_create recherche d'abord l'adresse e-mail.
            # Un utilisateur existant conserve ses informations,
            # son mot de passe et ses permissions.
            utilisateur, cree = Emprunteur.objects.get_or_create(
                email=email,
                defaults={
                    "prenom": ligne["prenom"],
                    "nom": ligne["nom"],
                    "numero_adherent": numero,
                    "role": role,
                },
            )

            # Une collision avec un compte superadministrateur
            # interrompt l'importation plutôt que de modifier
            # ses données ou de lui associer des réservations CSV.
            if utilisateur.is_superuser:
                raise CommandError(
                    f"Collision avec un superadministrateur : {email}"
                )

            if cree:
                # Le mot de passe de démonstration est attribué
                # uniquement aux nouveaux utilisateurs.
                utilisateur.set_password(settings.DEFAULT_PASSWORD)
                utilisateur.must_change_password = True

                utilisateur.save(
                    update_fields=[
                        "password",
                        "must_change_password",
                    ]
                )

            # Les IDs du CSV peuvent différer de ceux de SQLite.
            # Cette correspondance sera utilisée pour les emprunts.
            correspondances[int(ligne["id"])] = utilisateur.pk

        return correspondances

    def importer_reservations(self, correspondances):
        """
        Importe les réservations et conserve leurs dates historiques.

        Les réservations déjà présentes ne sont pas réinitialisées.
        En cas de collision entre deux réservations différentes
        portant le même ID, l'importation est annulée.

        Args:
            correspondances (dict): Associations entre les IDs
                utilisateurs du CSV et ceux de SQLite.
        """
        etats_valides = {etat.value for etat in Reservation.Etat}

        for ligne in self.lire_csv("actions.csv"):

            etat = ligne["etat"]

            if etat not in etats_valides:
                raise CommandError(
                    f"État de réservation invalide : {etat}"
                )

            id_utilisateur_csv = int(ligne["utilisateur_id"])

            if id_utilisateur_csv not in correspondances:
                raise CommandError(
                    f"Utilisateur CSV introuvable : {id_utilisateur_csv}"
                )

            utilisateur_id = correspondances[id_utilisateur_csv]
            livre_id = int(ligne["objet_id"])
            reservation_id = int(ligne["id"])

            # Une réservation existante ne doit pas être
            # modifiée lors d'une nouvelle importation.
            reservation, cree = Reservation.objects.get_or_create(
                pk=reservation_id,
                defaults={
                    "emprunteur_id": utilisateur_id,
                    "livre_id": livre_id,
                    "etat": etat,
                },
            )

            if not cree:
                # Un ID existant doit correspondre au même
                # utilisateur et au même livre.
                if (
                    reservation.emprunteur_id != utilisateur_id
                    or reservation.livre_id != livre_id
                ):
                    raise CommandError(
                        f"Collision sur la réservation ID {reservation_id}"
                    )

                # On conserve son état et ses dates actuels.
                continue

            # Les champs auto_now_add et auto_now génèrent
            # automatiquement des dates à la création.
            # On restaure donc les dates historiques du CSV.
            Reservation.objects.filter(
                pk=reservation.pk
            ).update(
                date_creation=date.fromisoformat(
                    ligne["date_creation"]
                ),
                date_modification=date.fromisoformat(
                    ligne["date_modification"]
                ),
            )

    def handle(self, *args, **options):
        """
        Exécute les différentes étapes de l'importation.

        transaction.atomic garantit que toutes les opérations
        seront annulées si une erreur interrompt l'import.
        """
        with transaction.atomic():

            # Les genres doivent exister avant les livres.
            self.importer_genres()

            # Les livres doivent exister avant les réservations.
            self.importer_livres()

            # On récupère les correspondances utilisateurs CSV/SQLite.
            correspondances = self.importer_utilisateurs()

            # On importe les réservations avec les bons utilisateurs.
            self.importer_reservations(correspondances)

        self.stdout.write(
            self.style.SUCCESS(
                "Import CSV terminé avec succès."
            )
        )
