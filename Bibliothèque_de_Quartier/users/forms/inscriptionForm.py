from django import forms
from django.contrib.auth.forms import UserCreationForm
from users.models import Emprunteur

class InscriptionForm(UserCreationForm):
    """Formulaire public de création d'un compte adhérent."""

    class Meta:
        model = Emprunteur
        fields = (
            "prenom",
            "nom",
            "email",
            "numero_adherent",
            "password1",
            "password2",
        )
        widgets = {
            "prenom": forms.TextInput(attrs={"autocomplete": "given-name"}),
            "nom": forms.TextInput(attrs={"autocomplete": "family-name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
        }

    def clean_numero_adherent(self):
        """
        Transforme un numéro non renseigné en NULL.

        Cela évite de stocker une chaîne vide, qui pourrait
        provoquer une erreur d'unicité entre plusieurs comptes.
        """
        numero = self.cleaned_data.get("numero_adherent")
        return numero.strip() if numero else None


class CustomPasswordChangeForm(forms.Form):
    pass
