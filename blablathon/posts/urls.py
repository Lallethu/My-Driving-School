from django.urls import path
from . import views

app_name = "posts"

urlpatterns = [
    path("", views.posts_list, name="posts_list"),
    path("create/", views.create_post, name="create"),
    path("<slug:slug>/", views.single, name="single"),
]
