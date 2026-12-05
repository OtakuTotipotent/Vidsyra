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
        "blogs/<slug:slug>/",
        views.blog_details,
        name="blog-detail",
    ),
    path(
        "about/",
        views.about,
        name="about",
    ),
    path(
        "login/",
        views.login,
        name="login",
    ),
    path(
        "signup/",
        views.signup,
        name="signup",
    ),
]
