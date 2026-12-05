from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Notification
from .serializers import NotificationSerializer


class NotificationListView(APIView):
    def get(self, request):
        qs = request.user.notifications.select_related("actor")[:100]
        unread = request.user.notifications.filter(read=False).count()
        return Response({
            "unread_count": unread,
            "results": NotificationSerializer(qs, many=True, context={"request": request}).data,
        })


class MarkReadView(APIView):
    def post(self, request, pk):
        request.user.notifications.filter(pk=pk).update(read=True)
        return Response({"read": True})


class MarkAllReadView(APIView):
    def post(self, request):
        request.user.notifications.filter(read=False).update(read=True)
        return Response({"detail": "Toutes les notifications sont marquées lues."},
                        status=status.HTTP_200_OK)
