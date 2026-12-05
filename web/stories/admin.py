from django.contrib import admin

from .models import Story, StoryView


class StoryViewInline(admin.TabularInline):
    model = StoryView
    extra = 0


@admin.register(Story)
class StoryAdmin(admin.ModelAdmin):
    list_display = ("author", "caption", "created_at", "expires_at")
    list_filter = ("created_at",)
    inlines = [StoryViewInline]
