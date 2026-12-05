from django.utils import timezone
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from notifications.services import notify

from .models import Like, Post, Repost
from .serializers import PostSerializer


class FeedPagination(PageNumberPagination):
    page_size = 20


def _serialize_feed_items(items, request):
    """items : liste de (post, repost_ou_None)."""
    posts = [p for p, _ in items]
    for p, r in items:
        p._repost = r
    posts.sort(key=lambda p: p._repost.created_at if p._repost else p.created_at, reverse=True)
    serializer = PostSerializer(posts, many=True, context={"request": request})
    return serializer.data


class FeedView(APIView):
    """Feed personnel : posts des gens que je suis + mes posts + leurs reposts."""

    def get(self, request):
        me = request.user
        followed_ids = list(me.following_relations.values_list("following_id", flat=True))
        author_ids = [me.id] + followed_ids

        posts = list(
            Post.objects.filter(parent=None, author_id__in=author_ids)
            .select_related("author", "author__filiere")
            .prefetch_related("likes", "reposts", "replies")[:200]
        )
        reposts = list(
            Repost.objects.filter(user_id__in=author_ids)
            .select_related("post", "post__author", "post__author__filiere", "user")[:200]
        )

        items = [(p, None) for p in posts] + [(r.post, r) for r in reposts]
        items = [it for it in items if it[0].parent is None]

        paginator = FeedPagination()
        page = paginator.paginate_queryset(items, request, view=self)
        return paginator.get_paginated_response(_serialize_feed_items(page, request))


class PostCreateView(APIView):
    def post(self, request):
        serializer = PostSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        post = serializer.save(author=request.user)
        # Réponse à un post → notification de l'auteur
        if post.parent and post.parent.author != request.user:
            notify(
                recipient=post.parent.author, actor=request.user,
                verb="reply", target=post.parent, preview=post.text,
            )
        return Response(PostSerializer(post, context={"request": request}).data,
                        status=status.HTTP_201_CREATED)


class PostDetailView(APIView):
    def get(self, request, pk):
        post = Post.objects.select_related("author").prefetch_related("likes", "reposts").get(pk=pk)
        return Response(PostSerializer(post, context={"request": request}).data)

    def delete(self, request, pk):
        post = Post.objects.get(pk=pk)
        if post.author != request.user:
            return Response({"detail": "Seul l'auteur peut supprimer ce post."},
                            status=status.HTTP_403_FORBIDDEN)
        post.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class PostRepliesView(APIView):
    def get(self, request, pk):
        replies = (
            Post.objects.filter(parent_id=pk)
            .select_related("author", "author__filiere")
            .prefetch_related("likes", "reposts", "replies")
        )
        paginator = FeedPagination()
        page = paginator.paginate_queryset(replies, request, view=self)
        serializer = PostSerializer(page, many=True, context={"request": request})
        return paginator.get_paginated_response(serializer.data)


class LikeToggleView(APIView):
    def post(self, request, pk):
        post = Post.objects.get(pk=pk)
        _, created = Like.objects.get_or_create(user=request.user, post=post)
        if created:
            notify(recipient=post.author, actor=request.user, verb="like",
                   target=post, preview=post.text)
        return Response({"liked": True, "like_count": post.likes.count()})

    def delete(self, request, pk):
        post = Post.objects.get(pk=pk)
        Like.objects.filter(user=request.user, post=post).delete()
        return Response({"liked": False, "like_count": post.likes.count()})


class RepostToggleView(APIView):
    def post(self, request, pk):
        post = Post.objects.get(pk=pk)
        if post.author == request.user:
            return Response({"detail": "Vous ne pouvez pas republier votre propre post."},
                            status=status.HTTP_400_BAD_REQUEST)
        _, created = Repost.objects.get_or_create(user=request.user, post=post)
        if created:
            notify(recipient=post.author, actor=request.user, verb="repost",
                   target=post, preview=post.text)
        return Response({"reposted": True, "repost_count": post.reposts.count()})

    def delete(self, request, pk):
        post = Post.objects.get(pk=pk)
        Repost.objects.filter(user=request.user, post=post).delete()
        return Response({"reposted": False, "repost_count": post.reposts.count()})
