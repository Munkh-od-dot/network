from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("following", views.following_posts, name="following_posts"),
    path("post/create", views.post_create, name="post_create"),
    path("post/like/<int:post_id>", views.post_like, name="post_like"),
    path("post/unlike/<int:post_id>", views.post_unlike, name="post_unlike"),
    path("post/update/<int:post_id>", views.post_update, name="post_update"),
    path("user/profile/<int:user_id>", views.user_profile, name="user_profile"),
    path("user/follow/<int:user_id>", views.user_follow, name="user_follow"),
    path("user/unfollow/<int:user_id>", views.user_unfollow, name="user_unfollow"),
]
