from rest_framework import serializers

from accounts.serializers import UserSerializer

from .models import Story, StoryView


class StorySerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    image = serializers.ImageField(required=True)
    view_count = serializers.IntegerField(source="views.count", read_only=True)
    has_viewed = serializers.SerializerMethodField()
    viewers = serializers.SerializerMethodField()

    class Meta:
        model = Story
        fields = ["id", "author", "image", "caption", "view_count", "has_viewed",
                  "viewers", "created_at", "expires_at"]
        read_only_fields = ["id", "author", "created_at", "expires_at"]

    def get_has_viewed(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return obj.views.filter(user=request.user).exists()
        return False

    def get_viewers(self, obj):
        # Liste des viewers uniquement pour l'auteur de la story
        request = self.context.get("request")
        if request and request.user.is_authenticated and obj.author == request.user:
            return UserSerializer([v.user for v in obj.views.select_related("user")],
                                  many=True, context=self.context).data
        return None
