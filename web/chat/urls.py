from django.urls import path

from . import views

app_name = "chat"

urlpatterns = [
    path("token/", views.ChatTokenView.as_view(), name="chat-token"),
    path("dm/", views.DMChannelView.as_view(), name="chat-dm"),
    path("groups/", views.GroupChannelView.as_view(), name="chat-groups"),
    path("channels/", views.MyChannelsView.as_view(), name="chat-channels"),
    path("filiere/", views.FiliereChannelView.as_view(), name="chat-filiere"),
]
