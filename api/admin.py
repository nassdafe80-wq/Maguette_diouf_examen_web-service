from django.contrib import admin
from .models import Auteur, Livre, Tag, Emprunt, ProfilLecteur


@admin.register(Auteur)
class AuteurAdmin(admin.ModelAdmin):
    list_display = ['nom', 'nationalite', 'date_creation']
    search_fields = ['nom', 'nationalite']
    list_filter = ['nationalite']


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['nom']
    search_fields = ['nom']


@admin.register(Livre)
class LivreAdmin(admin.ModelAdmin):
    list_display = ['titre', 'auteur', 'annee_publication', 'categorie', 'disponible']
    list_filter = ['categorie', 'disponible']
    search_fields = ['titre', 'isbn', 'auteur__nom']
    filter_horizontal = ['tags']
    list_editable = ['disponible']


@admin.register(Emprunt)
class EmpruntAdmin(admin.ModelAdmin):
    list_display = ['livre', 'utilisateur', 'date_emprunt', 'date_retour_prevue', 'rendu']
    list_filter = ['rendu']
    search_fields = ['livre__titre', 'utilisateur__username']
    list_editable = ['rendu']


@admin.register(ProfilLecteur)
class ProfilLecteurAdmin(admin.ModelAdmin):
    list_display = ['utilisateur', 'telephone']
    filter_horizontal = ['livres_favoris']
