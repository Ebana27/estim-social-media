from rest_framework import serializers

from accounts.serializers import UserSerializer

from .models import Like, Post, Repost


class PostSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    image = serializers.ImageField(required=False, allow_null=True)
    like_count = serializers.IntegerField(source="likes.count", read_only=True)
    reply_count = serializers.IntegerField(source="replies.count", read_only=True)
    has_liked = serializers.SerializerMethodField()
    has_reposted = serializers.SerializerMethodField()
    # Renseigné par la vue quand l'élément du feed est un repost
    reposted_by = serializers.SerializerMethodField()
    reposted_at = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = [
            "id", "author", "text", "image", "parent",
            "like_count", "reply_count", "has_liked", "has_reposted",
            "reposted_by", "reposted_at",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "author", "reposted_by", "reposted_at", "created_at", "updated_at"]

    def get_has_liked(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()
        return False

    def get_has_reposted(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return obj.reposts.filter(user=request.user).exists()
        return False

    def get_reposted_by(self, obj):
        repost = getattr(obj, "_repost", None)
        if repost:
            return UserSerializer(repost.user, context=self.context).data
        return None

    def get_reposted_at(self, obj):
        repost = getattr(obj, "_repost", None)
        return repost.created_at if repost else None
