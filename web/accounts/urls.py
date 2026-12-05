from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("auth/register/", views.RegisterView.as_view(), name="register"),
    path("auth/login/", views.LoginView.as_view(), name="login"),
    path("auth/google/", views.GoogleLoginView.as_view(), name="google-login"),
    path("auth/me/", views.MeView.as_view(), name="me"),
    path("auth/change-password/", views.ChangePasswordView.as_view(), name="change-password"),
    path("filieres/", views.FiliereListView.as_view(), name="filieres"),

    path("users/search/", views.UserSearchView.as_view(), name="user-search"),
    path("users/<int:pk>/", views.UserProfileView.as_view(), name="user-profile"),
    path("users/<int:pk>/follow/", views.FollowToggleView.as_view(), name="user-follow"),
    path("users/<int:pk>/followers/", views.FollowersListView.as_view(), name="user-followers"),
    path("users/<int:pk>/following/", views.FollowingListView.as_view(), name="user-following"),
]
