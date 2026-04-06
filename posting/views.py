from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import PostForm
from .models import Post, Comment


# 🏠 HOME / POST LIST (IMPORTANT - you were missing this)
def post_list(request):
    posts = Post.objects.all().order_by('-post_created_at')

    return render(request, 'home.html', {
        'posts': posts
    })


# ➕ CREATE POST
@login_required
def add_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.save()

            messages.success(request, "Post created successfully ✅")
            return redirect('posting:post_list')
    else:
        form = PostForm()

    return render(request, 'add_post.html', {'form': form})


# ✏️ EDIT POST
@login_required
def edit_post(request, pk):
    post = get_object_or_404(Post, pk=pk)

    # 🔒 Ownership check
    if request.user != post.user:
        return HttpResponseForbidden("You are not allowed to edit this post")

    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "Post updated successfully ✏️")
            return redirect('posting:detail', pk=post.pk)
    else:
        form = PostForm(instance=post)

    return render(request, 'edit.html', {'form': form, 'post': post})


# 🗑️ DELETE POST
@login_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk)

    # 🔒 Ownership check
    if request.user != post.user:
        return HttpResponseForbidden("You are not allowed to delete this post")

    if request.method == 'POST':
        post.delete()
        messages.success(request, "Post deleted successfully 🗑️")
        return redirect('users:home')

    return render(request, 'delete.html', {'post': post})


# 🔍 POST DETAIL + COMMENTS
def detail_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    comments = post.comments.all().order_by('-created_at')

    # ➕ ADD COMMENT
    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, "You must be logged in to comment")
            return redirect('users:login')

        text = request.POST.get('text')

        if text:
            Comment.objects.create(
                post=post,
                user=request.user,
                text=text
            )
            messages.success(request, "Comment added 💬")
            return redirect('posting:detail', pk=pk)

    return render(request, 'detail.html', {
        'details': post,
        'comments': comments
    })


# ✏️ EDIT COMMENT
@login_required
def edit_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)

    # 🔒 Ownership check
    if request.user != comment.user:
        messages.error(request, "You can only edit your own comment")
        return redirect('posting:detail', pk=comment.post.id)

    if request.method == 'POST':
        text = request.POST.get('text')

        if text:
            comment.text = text
            comment.save()

            messages.success(request, "Comment updated ✏️")
            return redirect('posting:detail', pk=comment.post.id)

    return render(request, 'edit_comment.html', {'comment': comment})


# 🗑️ DELETE COMMENT
@login_required
def delete_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)

    # 🔒 Owner OR post owner
    if request.user != comment.user and request.user != comment.post.user:
        messages.error(request, "You cannot delete this comment")
        return redirect('posting:detail', pk=comment.post.id)

    if request.method == 'POST':
        post_id = comment.post.id
        comment.delete()

        messages.success(request, "Comment deleted 🗑️")
        return redirect('posting:detail', pk=post_id)

    return render(request, 'delete_comment.html', {'comment': comment})