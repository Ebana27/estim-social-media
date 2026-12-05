from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Filiere, User


@admin.register(Filiere)
class FiliereAdmin(admin.ModelAdmin):
    list_display = ("code", "nom")


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("ESTIM", {"fields": ("photo_url", "filiere", "niveau", "role", "bio")}),
    )
    list_display = ("username", "email", "filiere", "role")