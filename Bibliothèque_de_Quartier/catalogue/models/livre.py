from django.db import models
from .genre import Genre
from django.core.validators import MinValueValidator, MaxValueValidator


class Livre(models.Model):
    titre = models.CharField(max_length=200)
    auteur = models.CharField(max_length=100)
    annee = models.IntegerField(validators=[ MinValueValidator(1850) , MaxValueValidator(2025) ])
    resume = models.TextField()
    exemplaires = models.IntegerField(validators=[ MinValueValidator(1) , MaxValueValidator(4) ])
    isbn = models.CharField(max_length=13, unique = True)
    genre = models.ForeignKey(
        Genre,
        on_delete=models.PROTECT,
        related_name="livres",
        db_column="categorie_id",
    )

    class Meta:
        # Table historique : conserve les clés étrangères de réservation.
        db_table = "app_livre"
