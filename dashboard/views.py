from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from blog_app.forms import AccountForm, BlogForm, ProfileForm
from blog_app.models import Blog, Category, UserProfile

# Create your views here.


@login_required(login_url='login')
def dashboard(request):
    category_count = Category.objects.all().count()
    posts = Blog.objects.filter(author=request.user)
    context = {
        'category_count': category_count,
        'post_count': posts.count(),
        'published_count': posts.filter(status='Published').count(),
        'draft_count': posts.filter(status='Draft').count(),
        'recent_posts': posts.order_by('-updated_at')[:5],
    }
    return render(request, 'dashboard/dashboard.html', context)

@login_required(login_url='login')
def post_list(request):
    posts = (
        Blog.objects.filter(author=request.user)
        .select_related('category')
        .order_by('-updated_at')
    )
    return render(request, 'dashboard/post_list.html', {'posts': posts})


@login_required(login_url='login')
def post_create(request):
    form = BlogForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        messages.success(request, 'Post created.')
        return redirect('post_list')
    return render(request, 'dashboard/post_form.html', {'form': form, 'page_title': 'Create post'})


@login_required(login_url='login')
def post_update(request, post_id):
    post = get_object_or_404(Blog, pk=post_id, author=request.user)
    form = BlogForm(request.POST or None, request.FILES or None, instance=post)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Post updated.')
        return redirect('post_list')
    return render(request, 'dashboard/post_form.html', {'form': form, 'page_title': 'Edit post'})


@login_required(login_url='login')
@require_http_methods(['GET', 'POST'])
def post_delete(request, post_id):
    post = get_object_or_404(Blog, pk=post_id, author=request.user)
    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Post deleted.')
        return redirect('post_list')
    return render(request, 'dashboard/post_confirm_delete.html', {'post': post})


@login_required(login_url='login')
def profile(request):
    user_profile, _ = UserProfile.objects.get_or_create(user=request.user)
    account_form = AccountForm(request.POST or None, instance=request.user)
    profile_form = ProfileForm(request.POST or None, request.FILES or None, instance=user_profile)

    account_is_valid = account_form.is_valid() if request.method == 'POST' else False
    profile_is_valid = profile_form.is_valid() if request.method == 'POST' else False
    if account_is_valid and profile_is_valid:
        with transaction.atomic():
            account_form.save()
            profile_form.save()
        messages.success(request, 'Profile updated.')
        return redirect('profile')

    return render(
        request,
        'dashboard/profile.html',
        {'account_form': account_form, 'profile_form': profile_form},
    )
