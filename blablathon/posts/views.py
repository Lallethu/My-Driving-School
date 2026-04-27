from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Post
from .forms import PostForm


# Lists all the posts
def posts_list(request):
    posts = Post.objects.all().order_by("-created_at")
    context = {"posts": posts}
    return render(request, "posts/list.html", context)


# View for a single post
def single(request, slug):
    post = Post.objects.get(slug=slug)
    context = {"post": post}
    return render(request, "posts/single.html", context)


# Create a new post
@login_required
def create_post(request):
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("intranet:intranet_home")
    else:
        form = PostForm()
    return render(request, "posts/create_post.html", {"form": form})
