# chat/services.py
from django.conf import settings
from stream_chat import StreamChat

client = StreamChat(
    api_key=settings.STREAM_API_KEY,
    api_secret=settings.STREAM_API_SECRET,
)

def sync_user(user):
    """Crée ou met à jour l'utilisateur côté Stream."""
    client.upsert_user({
        "id": str(user.id),
        "name": f"{user.prenom} {user.nom}",
        "image": user.photo_url or "",
        "filiere": user.filiere.code,
    })

def user_token(user):
    return client.create_token(str(user.id))

def ensure_filiere_channel(user):
    """Ajoute l'étudiant au canal de sa filière (créé s'il n'existe pas)."""
    code = user.filiere.code
    channel = client.channel("chat", f"filiere-{code}", {
        "name": f"Filière {code}",
    })
    channel.create(str(user.id))   # sans effet si le canal existe déjà
    channel.add_members([str(user.id)])

def delete_user(user):
    client.delete_user(str(user.id), mark_messages_deleted=True)