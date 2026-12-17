from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostForm
from .models import BlogPost


def index(request):
    """Public home page: every post, newest first."""
    posts = BlogPost.objects.order_by("-date_added", "-id")
    return render(request, "blogs/index.html", {"posts": posts})


@login_required
def new_post(request):
    """Only registered users may create a post."""
    form = BlogPostForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect("blogs:index")
    return render(request, "blogs/new_post.html", {"form": form})


@login_required
def edit_post(request, post_id):
    """Only the owner of a post may edit it."""
    post = get_object_or_404(BlogPost, pk=post_id)
    if post.author != request.user:
        return HttpResponseForbidden("You may only edit your own posts.")
    form = BlogPostForm(request.POST or None, instance=post)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("blogs:index")
    return render(request, "blogs/edit_post.html", {"form": form, "post": post})
