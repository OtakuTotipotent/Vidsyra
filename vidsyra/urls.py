from django.urls import path

from . import views

urlpatterns = [
    path(
        "",
        views.home,
        name="home",
    ),
    path(
        "blogs/",
        views.blogs,
        name="blogs",
    ),
    path(
        "blog-details/",
        views.blog_details,
        name="blog-details",
    ),
    path(
        "about",
        views.about,
        name="about",
    ),
]
