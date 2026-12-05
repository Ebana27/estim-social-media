from django.urls import path

from . import views

app_name = "stories"

urlpatterns = [
    path("create/", views.StoryCreateView.as_view(), name="story-create"),
    path("", views.StoryFeedView.as_view(), name="story-feed"),
    path("<int:pk>/", views.StoryDetailView.as_view(), name="story-detail"),
    path("<int:pk>/view/", views.StoryViewView.as_view(), name="story-view"),
]
