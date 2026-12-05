# chat/views.py
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from . import services

class ChatTokenView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        services.sync_user(user)
        services.ensure_filiere_channel(user)
        return Response({
            "api_key": settings.STREAM_API_KEY,
            "user_id": str(user.id),
            "token": services.user_token(user),
        })