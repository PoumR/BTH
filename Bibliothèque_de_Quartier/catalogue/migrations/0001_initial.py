"""Catalogue : modèles Genre et Livre, tables historiques conservées."""
import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Genre",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nom", models.CharField(max_length=50, unique=True)),
            ],
            options={"db_table": "app_genre"},
        ),
        migrations.CreateModel(
            name="Livre",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("titre", models.CharField(max_length=200)),
                ("auteur", models.CharField(max_length=100)),
                ("annee", models.IntegerField(validators=[django.core.validators.MinValueValidator(1850), django.core.validators.MaxValueValidator(2025)])),
                ("resume", models.TextField()),
                ("exemplaires", models.IntegerField(validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(4)])),
                ("isbn", models.CharField(max_length=13, unique=True)),
                ("genre", models.ForeignKey(db_column="categorie_id", on_delete=django.db.models.deletion.PROTECT, related_name="livres", to="catalogue.genre")),
            ],
            options={"db_table": "app_livre"},
        ),
    ]
