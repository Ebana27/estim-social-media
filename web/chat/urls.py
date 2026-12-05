from django.urls import path

from .views import ChatTokenView

app_name = "chat"

urlpatterns = [
    path("token/", ChatTokenView.as_view(), name="chat-token"),
]