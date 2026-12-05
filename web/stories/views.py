from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Story, StoryView
from .serializers import StorySerializer


class StoryCreateView(APIView):
    def post(self, request):
        serializer = StorySerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save(author=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class StoryFeedView(APIView):
    """Stories actives groupées par auteur (moi + les personnes que je suis)."""

    def get(self, request):
        me = request.user
        followed_ids = list(me.following_relations.values_list("following_id", flat=True))
        author_ids = [me.id] + followed_ids

        stories = (
            Story.active()
            .filter(author_id__in=author_ids)
            .select_related("author", "author__filiere")
            .prefetch_related("views")
        )
        groups = {}
        order = []
        for story in stories:
            key = story.author_id
            if key not in groups:
                groups[key] = {"author": story.author, "stories": [], "all_viewed": True}
                order.append(key)
            groups[key]["stories"].append(story)
            if not story.views.filter(user=me).exists():
                groups[key]["all_viewed"] = False

        result = []
        for key in order:
            g = groups[key]
            result.append({
                "author_id": key,
                "author": StorySerializer().fields["author"].to_representation(g["author"]),
                "all_viewed": g["all_viewed"],
                "stories": StorySerializer(
                    g["stories"], many=True, context={"request": request}
                ).data,
            })
        return Response(result)


class StoryDetailView(APIView):
    def get(self, request, pk):
        story = Story.active().select_related("author").prefetch_related("views").get(pk=pk)
        return Response(StorySerializer(story, context={"request": request}).data)

    def delete(self, request, pk):
        story = Story.objects.get(pk=pk)
        if story.author != request.user:
            return Response({"detail": "Seul l'auteur peut supprimer cette story."},
                            status=status.HTTP_403_FORBIDDEN)
        story.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class StoryViewView(APIView):
    """Marque une story comme vue (statistiques pour l'auteur)."""

    def post(self, request, pk):
        story = Story.active().get(pk=pk)
        StoryView.objects.get_or_create(story=story, user=request.user)
        return Response({"viewed": True, "view_count": story.views.count()})
