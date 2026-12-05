from django.contrib.auth.models import AbstractUser
from django.db import models


class Filiere(models.Model):
    code = models.CharField(max_length=10, unique=True)  # GI, GEER, QHSE, TL...
    nom = models.CharField(max_length=100)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return self.code


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = "student", "Étudiant"
        TEACHER = "teacher", "Enseignant"
        ADMIN = "admin", "Administration"

    # first_name = prénom et last_name = nom : déjà fournis par AbstractUser
    email = models.EmailField(unique=True)
    photo_url = models.URLField(max_length=255, blank=True)
    filiere = models.ForeignKey(
        Filiere,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="users",
    )
    niveau = models.CharField(max_length=20, blank=True)  # L1, L2, L3, M1, M2...
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STUDENT)
    bio = models.TextField(blank=True)

    def __str__(self):
        return self.username