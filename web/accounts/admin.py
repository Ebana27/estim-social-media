from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Filiere, Follow, User


@admin.register(Filiere)
class FiliereAdmin(admin.ModelAdmin):
    list_display = ("code", "nom")


class FollowInline(admin.TabularInline):
    model = Follow
    fk_name = "follower"
    extra = 0


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("ESM", {"fields": ("role", "filiere", "niveau", "bio", "photo", "photo_url", "google_id")}),
    )
    list_filter = UserAdmin.list_filter + ("role", "filiere", "niveau")
    list_display = ("username", "email", "role", "filiere", "niveau", "is_staff")
    inlines = [FollowInline]


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ("follower", "following", "created_at")
