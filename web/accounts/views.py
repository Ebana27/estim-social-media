from django.conf import settings
from django.db.models import Q
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenObtainPairSerializer

from notifications.services import notify
from .models import Follow, Filiere, User
from .serializers import (
    FiliereSerializer, RegisterSerializer, UpdateProfileSerializer, UserSerializer,
)


class FiliereListView(APIView):
    """Liste des filières ( inscription / filtrage )."""

    def get(self, request):
        serializer = FiliereSerializer(Filiere.objects.all(), many=True)
        return Response(serializer.data)


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": UserSerializer(user, context={"request": request}).data,
        }, status=status.HTTP_201_CREATED)


class LoginSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["username"] = user.username
        token["role"] = user.role
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user, context=self.context).data
        return data


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer


class GoogleLoginView(APIView):
    """
    Connexion / inscription via Google.
    Le client Expo envoie l'id_token obtenu après le flux Google Sign-In.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        id_token_str = request.data.get("id_token")
        if not id_token_str:
            return Response({"detail": "id_token manquant."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            from google.oauth2 import id_token as google_id_token
            from google.auth.transport import requests as google_requests

            info = google_id_token.verify_oauth2_token(
                id_token_str, google_requests.Request(), settings.GOOGLE_CLIENT_ID or None
            )
            if info.get("iss") not in ("accounts.google.com", "https://accounts.google.com"):
                raise ValueError("Emetteur invalide")
        except Exception:
            return Response({"detail": "id_token Google invalide."}, status=status.HTTP_401_UNAUTHORIZED)

        email = info["email"]
        user = User.objects.filter(email__iexact=email).first()
        created = False
        if user is None:
            base = email.split("@")[0].replace(".", "_")
            username, i = base, 1
            while User.objects.filter(username=username).exists():
                username = f"{base}{i}"
                i += 1
            user = User.objects.create(
                username=username,
                email=email,
                first_name=info.get("given_name", ""),
                last_name=info.get("family_name", ""),
                photo_url=info.get("picture", ""),
                google_id=info.get("sub", ""),
            )
            created = True
        elif not user.google_id:
            user.google_id = info.get("sub", "")
            user.save(update_fields=["google_id"])

        refresh = RefreshToken.for_user(user)
        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": UserSerializer(user, context={"request": request}).data,
            "is_new": created,
        })


class MeView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user, context={"request": request}).data)

    def patch(self, request):
        serializer = UpdateProfileSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserSerializer(request.user, context={"request": request}).data)

    def delete(self, request):
        """Suppression du compte : supprime aussi l'utilisateur côté Stream."""
        from chat.services import delete_user as stream_delete_user
        user = request.user
        try:
            stream_delete_user(user)
        except Exception:
            pass  # Stream indisponible : on supprime quand même localement
        user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ChangePasswordView(APIView):
    def post(self, request):
        old = request.data.get("old_password")
        new = request.data.get("new_password")
        if not request.user.check_password(old):
            return Response({"detail": "Ancien mot de passe incorrect."}, status=status.HTTP_400_BAD_REQUEST)
        request.user.set_password(new)
        request.user.save(update_fields=["password"])
        return Response({"detail": "Mot de passe modifié."})


class UserProfileView(APIView):
    def get(self, request, pk):
        user = User.objects.get(pk=pk)
        return Response(UserSerializer(user, context={"request": request}).data)


class UserSearchView(APIView):
    """Recherche d'utilisateurs par nom / prénom / username."""

    def get(self, request):
        q = request.query_params.get("q", "").strip()
        users = User.objects.all()
        if q:
            users = users.filter(
                Q(username__icontains=q)
                | Q(first_name__icontains=q)
                | Q(last_name__icontains=q)
            )
        page = self.paginate(request, users[:50])
        return Response(UserSerializer(page, many=True, context={"request": request}).data)

    @staticmethod
    def paginate(request, queryset):
        return queryset


class FollowToggleView(APIView):
    """POST suivre / DELETE ne plus suivre."""

    def post(self, request, pk):
        target = User.objects.get(pk=pk)
        if target == request.user:
            return Response({"detail": "Vous ne pouvez pas vous suivre vous-même."},
                            status=status.HTTP_400_BAD_REQUEST)
        _, created = Follow.objects.get_or_create(follower=request.user, following=target)
        if created:
            notify(recipient=target, actor=request.user, verb="follow")
        return Response({"following": True})

    def delete(self, request, pk):
        Follow.objects.filter(follower=request.user, following_id=pk).delete()
        return Response({"following": False})


class FollowersListView(APIView):
    def get(self, request, pk):
        users = [rel.follower for rel in
                 User.objects.get(pk=pk).follower_relations.select_related("follower")[:50]]
        return Response(UserSerializer(users, many=True, context={"request": request}).data)


class FollowingListView(APIView):
    def get(self, request, pk):
        users = [rel.following for rel in
                 User.objects.get(pk=pk).following_relations.select_related("following")[:50]]
        return Response(UserSerializer(users, many=True, context={"request": request}).data)
