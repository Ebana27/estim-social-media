"""Création de notifications (appelé depuis les autres apps)."""
from django.contrib.auth import get_user_model

from .models import Notification

User = get_user_model()


def notify(recipient, actor, verb, target=None, preview=""):
    if not recipient or recipient.pk == actor.pk:
        return None
    return Notification.objects.create(
        recipient=recipient,
        actor=actor,
        verb=verb,
        target_id=getattr(target, "pk", None),
        preview=preview[:140],
    )
