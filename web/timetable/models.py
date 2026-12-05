from django.conf import settings
from django.db import models


class Cours(models.Model):
    class Jour(models.TextChoices):
        LUNDI = "lundi", "Lundi"
        MARDI = "mardi", "Mardi"
        MERCREDI = "mercredi", "Mercredi"
        JEUDI = "jeudi", "Jeudi"
        VENDREDI = "vendredi", "Vendredi"
        SAMEDI = "samedi", "Samedi"

    class TypeCours(models.TextChoices):
        CM = "cm", "Cours magistral"
        TD = "td", "Travaux dirigés"
        TP = "tp", "Travaux pratiques"

    filiere = models.ForeignKey("accounts.Filiere", on_delete=models.PROTECT, related_name="cours")
    niveau = models.CharField(max_length=20)  # L1, L2, L3, M1, M2...
    matiere = models.CharField(max_length=120)
    enseignant = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="cours",
    )
    jour = models.CharField(max_length=10, choices=Jour.choices)
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    salle = models.CharField(max_length=30, blank=True)

    class Meta:
        ordering = ["jour", "heure_debut"]
        unique_together = ("filiere", "niveau", "jour", "heure_debut")
        verbose_name_plural = "Cours"

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.heure_fin and self.heure_debut and self.heure_fin <= self.heure_debut:
            raise ValidationError("L'heure de fin doit être après l'heure de début.")

    def __str__(self):
        return f"{self.filiere.code} {self.niveau} — {self.matiere} ({self.jour})"
