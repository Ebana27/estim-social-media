from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Filiere, User


class FiliereSerializer(serializers.ModelSerializer):
    class Meta:
        model = Filiere
        fields = ["id", "code", "nom"]


class UserSerializer(serializers.ModelSerializer):
    filiere = FiliereSerializer(read_only=True)
    filiere_id = serializers.PrimaryKeyRelatedField(
        source="filiere", queryset=Filiere.objects.all(),
        write_only=True, required=False, allow_null=True,
    )
    followers_count = serializers.SerializerMethodField()
    following_count = serializers.SerializerMethodField()
    is_following = serializers.SerializerMethodField()
    posts_count = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id", "username", "first_name", "last_name", "email", "bio",
            "photo_url", "photo", "avatar", "filiere", "filiere_id", "niveau",
            "role", "followers_count", "following_count", "is_following",
            "posts_count", "date_joined",
        ]
        read_only_fields = ["id", "role", "avatar", "date_joined"]

    def get_followers_count(self, obj):
        return obj.follower_relations.count()

    def get_following_count(self, obj):
        return obj.following_relations.count()

    def get_posts_count(self, obj):
        return obj.posts.count()

    def get_is_following(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return obj.follower_relations.filter(follower=request.user).exists()
        return False


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)

    class Meta:
        model = User
        fields = [
            "username", "email", "password",
            "first_name", "last_name",
            "filiere", "niveau", "role",
        ]

    def validate_role(self, value):
        # Seul un compte existant admin/teacher peut créer teacher/admin via API
        request = self.context.get("request")
        if value in (User.Role.TEACHER, User.Role.ADMIN):
            if not (request and request.user.is_authenticated
                    and request.user.role in (User.Role.ADMIN, User.Role.TEACHER)):
                return User.Role.STUDENT
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UpdateProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "bio", "photo", "photo_url", "filiere", "niveau"]
