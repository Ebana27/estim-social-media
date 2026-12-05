from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services


class ChatTokenView(APIView):
    """Token Stream pour le SDK côté client (expo / React Native)."""

    def post(self, request):
        user = request.user
        services.sync_user(user)
        services.ensure_filiere_channel(user)
        return Response({
            "api_key": services.client.api_key,
            "user_id": str(user.id),
            "user": {
                "id": str(user.id),
                "name": user.full_name,
                "image": user.avatar or "",
            },
            "token": services.user_token(user),
        })


class DMChannelView(APIView):
    """POST {"user_id": 42} → ouvre (ou retrouve) la conversation 1-1."""

    def post(self, request):
        other_id = request.data.get("user_id")
        if not other_id or int(other_id) == request.user.id:
            return Response({"detail": "user_id invalide."}, status=status.HTTP_400_BAD_REQUEST)
        channel = services.open_dm(request.user, request.user.__class__.objects.get(pk=other_id))
        return Response(services.channel_details(channel))


class GroupChannelView(APIView):
    """POST {"name": "...", "member_ids": [1,2,3], "image"?: url} → crée un groupe."""

    def post(self, request):
        name = (request.data.get("name") or "").strip()
        member_ids = [int(i) for i in request.data.get("member_ids", [])]
        if not name or not member_ids:
            return Response({"detail": "name et member_ids sont requis."},
                            status=status.HTTP_400_BAD_REQUEST)
        channel = services.create_group(
            request.user, name, member_ids, image=request.data.get("image")
        )
        return Response(services.channel_details(channel), status=status.HTTP_201_CREATED)


class MyChannelsView(APIView):
    """GET → liste de mes conversations (1-1, groupes, filières)."""

    def get(self, request):
        channels = services.my_channels(request.user)
        data = [{
            "id": c.id,
            "type": c.channel_type,
            "name": c.name or "",
            "image": c.image or "",
        } for c in channels]
        return Response(data)


class FiliereChannelView(APIView):
    """POST → rejoint le canal de sa filière."""

    def post(self, request):
        channel = services.ensure_filiere_channel(request.user)
        if channel is None:
            return Response({"detail": "Aucune filière associée au compte."},
                            status=status.HTTP_400_BAD_REQUEST)
        return Response(services.channel_details(channel))
