from django.urls import path

from . import views

app_name = "timetable"

urlpatterns = [
    path("", views.TimetableView.as_view(), name="timetable"),
    path("<int:pk>/", views.CoursDetailView.as_view(), name="cours-detail"),
]
