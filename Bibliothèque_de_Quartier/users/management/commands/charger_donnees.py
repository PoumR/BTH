from pathlib import Path

from django.apps import apps
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.hashers import make_password

from django.db import transaction
import tablib

from Bibliothèque_de_Quartier.resources import get_resource_for_model

donnees = {
    "emprunteur": {
        "modele": "users.emprunteur",
        "fichier": f"{settings.BASE_DIR}/donnees/utilisateurs.csv",
    },
    "genre": {
        "modele": "catalogue.genre",
        "fichier": f"{settings.BASE_DIR}/donnees/categories.csv",
    },
    "livre": {
        "modele": "catalogue.livre",
        "fichier": f"{settings.BASE_DIR}/donnees/objets.csv",
    },
    "reservation": {
        "modele": "reservation.reservation",
        "fichier": f"{settings.BASE_DIR}/donnees/actions.csv",
    },
}

class Command(BaseCommand):
    help = "Importe le contenu d'un fichier csv dans la table indiqué"

    def handle(self, *args, **options):
        # Sans mot de passe par défaut, les comptes seraient créés inutilisables
        default_password = getattr(settings, "DEFAULT_PASSWORD", None)
        if not default_password:
            raise CommandError(
                "DEFAULT_PASSWORD est absent ou vide dans le fichier .env : "
                "aucun compte de démonstration ne pourrait se connecter."
            )

        for item in donnees:
            modele = donnees[item]['modele']
            fichier = donnees[item]['fichier']
        
            try:
                modele = apps.get_model(modele)
            except (LookupError, ValueError) as exc:
                raise CommandError(f"Modèle introuvable : {modele}") from exc

            # On s'assure que l'insertion ne sera pas incomplète
            with transaction.atomic():
                self.stdout.write(f"Import de {modele.__name__} depuis {fichier}...")

                # On récupère la bonne ressource
                resource = get_resource_for_model(modele)

                # On charge le CSV
                dataset = tablib.Dataset()
                with open(fichier,'r',encoding='utf-8') as f:
                    dataset.load(f.read(),format='csv',delimiter=',')

                # Import du fichier (avec levée d'erreur)
                resultat = resource.import_data(dataset,dry_run=False,raise_errors=True)
                
                # === Mise en place du HASH sur le password ===
                if "password" in [f.name for f in modele._meta.get_fields()]:
                    hashed = make_password(settings.DEFAULT_PASSWORD)
                    modele.objects.filter(password="").update(
                        password=hashed
                    )

                self.stdout.write(self.style.SUCCESS(f"-> {resultat.total_rows} lignes importées."))