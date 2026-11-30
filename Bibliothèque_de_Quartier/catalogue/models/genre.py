from django.db import models

class Genre(models.Model):
    nom = models.CharField(max_length=50, unique = True)

    class Meta:
        # Table historique : aucun déplacement de données en SQLite.
        db_table = "app_genre"
