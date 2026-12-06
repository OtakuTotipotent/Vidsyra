from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("articles/", views.articles, name="articles"),
    path("article-details/", views.article_details, name="article-details"),
    path("articles/<slug:slug>/", views.article_details, name="article-detail"),
    path("about/", views.about, name="about"),
    path("login/", views.login, name="login"),
    path("signup/", views.signup, name="signup"),
]
