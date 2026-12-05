from django.urls import path

from . import views

app_name = "feeds"

urlpatterns = [
    path("feed/", views.FeedView.as_view(), name="feed"),
    path("posts/create/", views.PostCreateView.as_view(), name="post-create"),
    path("posts/<int:pk>/", views.PostDetailView.as_view(), name="post-detail"),
    path("posts/<int:pk>/replies/", views.PostRepliesView.as_view(), name="post-replies"),
    path("posts/<int:pk>/like/", views.LikeToggleView.as_view(), name="post-like"),
    path("posts/<int:pk>/repost/", views.RepostToggleView.as_view(), name="post-repost"),
]
