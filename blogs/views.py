from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostForm
from .models import BlogPost


def index(request):
    posts = BlogPost.objects.order_by('-date_added')
    return render(request, 'blogs/index.html', {'posts': posts})


def post_detail(request, post_id):
    post = get_object_or_404(BlogPost, id=post_id)
    return render(request, 'blogs/post_detail.html', {'post': post})


@login_required
def new_post(request):
    if request.method != 'POST':
        form = BlogPostForm()
    else:
        form = BlogPostForm(data=request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user
            post.save()
            return redirect('blogs:index')

    return render(request, 'blogs/post_form.html', {'form': form, 'title': 'Новая публикация'})


@login_required
def edit_post(request, post_id):
    post = get_object_or_404(BlogPost, id=post_id, owner=request.user)

    if request.method != 'POST':
        form = BlogPostForm(instance=post)
    else:
        form = BlogPostForm(instance=post, data=request.POST)
        if form.is_valid():
            form.save()
            return redirect('blogs:post_detail', post_id=post.id)

    return render(request, 'blogs/post_form.html', {'form': form, 'title': 'Редактирование публикации'})
