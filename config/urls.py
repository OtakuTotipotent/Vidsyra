from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path(
        "admin/",
        admin.site.urls,
    ),
    path(
        "",
        include("videos.urls"),
    ),
    path(
        "blogs/",
        include("articles.urls"),
    ),
    path(
        "generation/",
        include("generation.urls"),
    ),
]
