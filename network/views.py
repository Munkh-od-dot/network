import json
from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt

from network.helpers.data_helper import get_paged_data
from .models import Following, User, UserPost


def index(request):
    pageNumber = request.GET.get("page", 1)

    allPosts = UserPost.objects.filter(
        is_deleted=False).order_by("-created_at")

    return render(request, "network/index.html", get_paged_data(allPosts, "allPosts", pageNumber))


@login_required
def following_posts(request):
    pageNumber = request.GET.get("page", 1)

    fusers = Following.objects.filter(from_user=request.user).all()
    ids = [fuser.to_user for fuser in fusers]
    followingPosts = UserPost.objects.filter(
        user__in=ids, is_deleted=False).order_by("-created_at")

    return render(request, "network/following.html", get_paged_data(followingPosts, "followingPosts", pageNumber))


@csrf_exempt
@login_required
def post_create(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST request required!"}, status=400)

    data = json.loads(request.body)
    content = data.get("content")
    if len(content.strip()) < 1:
        return JsonResponse({"error": "Post cannot be empty!"}, status=400)

    newPost = UserPost()
    newPost.user = request.user
    newPost.content = content
    newPost.save()
    postHtml = render(request, "network/post.html", {
        "onePost": newPost
    }).content.decode()
    return JsonResponse({
        "message": "Post successfully.",
        "data": postHtml, "post_id": newPost.id
    }, status=201)


@csrf_exempt
@login_required
def post_update(request, post_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST request required!"}, status=400)

    data = json.loads(request.body)
    content = data.get("content")
    if len(content.strip()) < 1:
        return JsonResponse({"error": "Post cannot be empty!"}, status=400)

    newPost = UserPost.objects.get(id=post_id)
    if (newPost.user != request.user):
        return JsonResponse({"error": "Cannot update this post!"}, status=400)

    newPost.content = content
    newPost.save()

    return JsonResponse({
        "message": "Post successfully.",
        "data": content, "post_id": newPost.id
    }, status=202)


@csrf_exempt
@login_required
def post_like(request, post_id):
    userPost = get_object_or_404(UserPost, id=post_id)
    if request.user not in userPost.likelist.all():
        userPost.likelist.add(request.user)
        userPost.like_count += 1
        userPost.save()
    return JsonResponse({
        "post_id": userPost.id, "like_count": userPost.like_count, "label": "Unlike"
    }, status=200)


@csrf_exempt
@login_required
def post_unlike(request, post_id):
    userPost = get_object_or_404(UserPost, id=post_id)
    if request.user in userPost.likelist.all():
        userPost.likelist.remove(request.user)
        userPost.like_count -= 1
        userPost.save()
    return JsonResponse({
        "post_id": userPost.id, "like_count": userPost.like_count, "label": "Like"
    }, status=200)


@login_required
def user_profile(request, user_id):
    pageNumber = request.GET.get("page", 1)

    to_user = get_object_or_404(User, id=user_id)
    userPosts = UserPost.objects.filter(
        user=to_user, is_deleted=False).order_by("-created_at")
    is_followed = Following.objects.filter(
        from_user=request.user, to_user=to_user).count()

    result = get_paged_data(userPosts, "userPosts", pageNumber)
    result["to_user"] = to_user
    result["is_followed"] = is_followed

    return render(request, "network/profile.html", result)


@csrf_exempt
@login_required
def user_follow(request, user_id):
    to_user = get_object_or_404(User, id=user_id)
    following = Following.objects.filter(
        from_user=request.user, to_user=to_user)
    is_followed = following.count()
    if is_followed > 0:
        return JsonResponse({"error": "Already followed!"}, status=400)

    following = Following()
    following.from_user = request.user
    following.to_user = to_user
    following.save()
    to_user.followers += 1
    to_user.save()
    request.user.follows += 1
    request.user.save()
    return JsonResponse({
        "followers": to_user.followers, "label": "Unfollow"
    }, status=200)


@csrf_exempt
@login_required
def user_unfollow(request, user_id):
    to_user = get_object_or_404(User, id=user_id)
    following = Following.objects.filter(
        from_user=request.user, to_user=to_user)
    is_followed = following.count()
    if is_followed < 1:
        return JsonResponse({"error": "Already unfollowed!"}, status=400)

    following.delete()
    to_user.followers -= 1
    to_user.save()
    request.user.follows -= 1
    request.user.save()
    return JsonResponse({
        "followers": to_user.followers, "label": "Follow"
    }, status=200)


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "network/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "network/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "network/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "network/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "network/register.html")
