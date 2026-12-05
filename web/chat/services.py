# chat/services.py
from django.conf import settings
from stream_chat import StreamChat

client = StreamChat(
    api_key=settings.STREAM_API_KEY,
    api_secret=settings.STREAM_API_SECRET,
)


# ---------- Utilisateurs ----------

def sync_user(user):
    """Crée ou met à jour l'utilisateur côté Stream (appelé à chaque save)."""
    client.upsert_user({
        "id": str(user.id),
        "name": user.full_name,
        "image": user.avatar or "",
        "role": user.role,
        "filiere": user.filiere.code if user.filiere else "",
        "niveau": user.niveau or "",
    })


def user_token(user, exp=None):
    """Token côté client (connexion SDK React Native)."""
    return client.create_token(str(user.id), exp=exp)


def delete_user(user):
    client.delete_user(str(user.id), mark_messages_deleted=True)


# ---------- Canaux ----------

def ensure_filiere_channel(user):
    """Ajoute l'étudiant au canal de sa filière (créé s'il n'existe pas)."""
    if not user.filiere:
        return None
    code = user.filiere.code
    channel = client.channel("messaging", f"filiere-{code}", {
        "name": f"Filière {code}",
        "filiere": code,
        "auto_join": True,
    })
    channel.create(str(user.id))  # sans effet si le canal existe déjà
    channel.add_members([str(user.id)])
    return channel


def open_dm(me, other):
    """Conversation 1-1 : identifiant déterministe pour éviter les doublons."""
    ids = sorted([str(me.id), str(other.id)])
    channel = client.channel("messaging", f"dm-{ids[0]}-{ids[1]}")
    channel.create(str(me.id))
    channel.add_members(ids)
    return channel


def create_group(me, name, member_ids, image=None):
    """Groupe de discussion (amis, promo, club...)."""
    members = sorted(set([str(me.id)] + [str(i) for i in member_ids]))
    data = {"name": name, "members": members, "created_by_id": str(me.id)}
    if image:
        data["image"] = image
    channel = client.channel("messaging", data=data)
    channel.create(str(me.id))
    return channel


def my_channels(user):
    """Canaux de l'utilisateur, triés par activité (côté serveur)."""
    return client.query_channels(
        filter_conditions={"members": {"$in": [str(user.id)]}},
        sort=[{"last_message_at": -1}],
        limit=50,
    )


def channel_details(channel):
    state = channel.query()
    return {
        "id": channel.id,
        "type": channel.channel_type,
        "name": state.get("channel", {}).get("name", ""),
        "image": state.get("channel", {}).get("image", ""),
        "members": [m.get("user", {}).get("id") for m in state.get("members", [])],
        "created_by": (state.get("channel", {}).get("created_by") or {}).get("id"),
    }
