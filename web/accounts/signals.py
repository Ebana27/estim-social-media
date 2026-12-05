from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from .models import User


def _stream():
    try:
        from chat import services as chat_services
        return chat_services
    except Exception:
        return None


@receiver(post_save, sender=User)
def sync_user_to_stream(sender, instance, created, **kwargs):
    """Toute création / modification de profil est répercutée sur Stream."""
    services = _stream()
    if services:
        try:
            services.sync_user(instance)
        except Exception:
            pass


@receiver(post_delete, sender=User)
def delete_user_from_stream(sender, instance, **kwargs):
    services = _stream()
    if services:
        try:
            services.delete_user(instance)
        except Exception:
            pass
