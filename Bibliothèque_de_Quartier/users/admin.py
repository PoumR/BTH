from django.contrib import admin
from .models import Emprunteur


@admin.register(Emprunteur)
class EmprunteurAdmin(admin.ModelAdmin):
    """
    Administration des comptes de la bibliothèque.

    Seul un superadministrateur peut consulter les comptes
    et attribuer le rôle de gestionnaire.
    """

    # Colonnes affichées dans la liste des utilisateurs.
    list_display = ("email", "prenom", "nom", "role", "is_active")

    # Filtres et recherche pour faciliter la gestion des comptes.
    list_filter = ("role", "is_active")
    search_fields = ("email", "prenom", "nom")

    # Champs modifiables dans la fiche d'un utilisateur.
    # Le mot de passe et les privilèges Django sont exclus.
    fields = (
        "prenom",
        "nom",
        "email",
        "role",
        "is_active",
    )

    def has_module_permission(self, request):
        """Réserver l'affichage de cette section aux superadmins."""
        return request.user.is_active and request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        """Autoriser uniquement les superadmins à consulter les comptes."""
        return request.user.is_active and request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        """Autoriser uniquement les superadmins à modifier les comptes."""
        return request.user.is_active and request.user.is_superuser

    def has_add_permission(self, request):
        """La création des comptes passe par l'inscription publique."""
        return False

    def has_delete_permission(self, request, obj=None):
        """Éviter toute suppression accidentelle depuis l'administration."""
        return False
