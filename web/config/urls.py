from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),

    # Auth & profils : /api/auth/... et /api/users/...
    path("api/", include("accounts.urls")),

    # Chat (Stream) : /api/chat/...
    path("api/chat/", include("chat.urls")),

    # Feed (posts, likes, reposts, réponses) : /api/feed/, /api/posts/...
    path("api/", include("feeds.urls")),

    # Stories : /api/stories/...
    path("api/stories/", include("stories.urls")),

    # Emploi du temps : /api/timetable/...
    path("api/timetable/", include("timetable.urls")),

    # Notifications : /api/notifications/...
    path("api/notifications/", include("notifications.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
