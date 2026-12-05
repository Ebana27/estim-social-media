from django.contrib import admin

from .models import Cours


@admin.register(Cours)
class CoursAdmin(admin.ModelAdmin):
    list_display = ("filiere", "niveau", "matiere", "jour", "heure_debut", "heure_fin", "salle", "enseignant")
    list_filter = ("filiere", "niveau", "jour")
    search_fields = ("matiere", "salle", "enseignant__username")
