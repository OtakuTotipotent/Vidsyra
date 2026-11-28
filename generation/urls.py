from django.urls import path

from generation import views

app_name = "generation"

urlpatterns = [
    path(
        "blog/<int:video_id>/",
        views.generate_blog_view,
        name="generate-blog",
    ),
]
