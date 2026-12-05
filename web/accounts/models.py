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

    email = models.EmailField(unique=True)
    photo_url = models.URLField(max_length=255, blank=True)          # avatar Google / URL externe
    photo = models.ImageField(upload_to="avatars/", blank=True, null=True)  # avatar uploadé
    filiere = models.ForeignKey(
        Filiere, on_delete=models.PROTECT, null=True, blank=True, related_name="users"
    )
    niveau = models.CharField(max_length=20, blank=True)  # L1, L2, L3, M1, M2...
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STUDENT)
    bio = models.TextField(blank=True)
    google_id = models.CharField(max_length=64, blank=True, db_index=True)

    REQUIRED_FIELDS = ["email"]

    # Compatibilité avec le code existant (prenom / nom)
    @property
    def prenom(self):
        return self.first_name

    @property
    def nom(self):
        return self.last_name

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username

    @property
    def avatar(self):
        """URL de l'avatar : upload local prioritaire, sinon URL externe."""
        if self.photo:
            return self.photo.url
        return self.photo_url

    def __str__(self):
        return self.username


class Follow(models.Model):
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name="following_relations")
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name="follower_relations")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("follower", "following")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.follower} suit {self.following}"
