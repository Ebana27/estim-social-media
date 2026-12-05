from django.contrib import admin

from .models import Like, Post, Repost


class LikeInline(admin.TabularInline):
    model = Like
    extra = 0


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("author", "text", "parent", "created_at")
    list_filter = ("created_at",)
    search_fields = ("text", "author__username")
    inlines = [LikeInline]


@admin.register(Repost)
class RepostAdmin(admin.ModelAdmin):
    list_display = ("user", "post", "created_at")
