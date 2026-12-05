from django.conf import settings
from django.db import models


class Notification(models.Model):
    class Verb(models.TextChoices):
        FOLLOW = "follow", "a commencé à vous suivre"
        LIKE = "like", "a aimé votre publication"
        REPOST = "repost", "a republié votre publication"
        REPLY = "reply", "a répondu à votre publication"
        MENTION = "mention", "vous a mentionné"

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+"
    )
    verb = models.CharField(max_length=20, choices=Verb.choices)
    target_id = models.PositiveIntegerField(null=True, blank=True)  # ex: id du post
    preview = models.CharField(max_length=140, blank=True)          # extrait du texte ciblé
    read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.actor} {self.get_verb_display()} → {self.recipient}"
