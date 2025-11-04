from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    pass

    avatar_url = models.URLField(default='/userpic.png')
    followers = models.IntegerField(default=0)
    follows = models.IntegerField(default=0)

    def __str__(self) -> str:
        return f'{self.username}'

    def serialize(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "avatar_url": self.avatar_url,
            "followers": self.followers,
            "follows": self.follows,
        }


class UserPost(models.Model):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="post_writers")
    content = models.TextField(blank=False, null=False)
    like_count = models.IntegerField(default=0)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    modified_at = models.DateTimeField(auto_now=True)

    likelist = models.ManyToManyField(
        'User', related_name='postlikes', blank=True)

    def serialize(self):
        return {
            "id": self.id,
            "user_id": self.user.id,
            "username": self.user.username,
            "like_count": self.like_count,
            "is_deleted": self.is_deleted,
            "created_at": self.created_at.strftime("%b %d %Y, %I:%M %p"),
            "modified_at": self.created_at.strftime("%b %d %Y, %I:%M %p"),
            "liked_users": [likeuser.serialize() for likeuser in self.likelist.all()]
        }

    def __str__(self) -> str:
        return f'{self.user}: {self.content}'


class Following(models.Model):
    from_user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="from_users")
    to_user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="to_users")