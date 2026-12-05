from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import CommentForm, RegistrationForm, LoginForm
from .models import About, Blog, Category, Comment

# Create your views here.


def index(request):
    featured_posts = Blog.objects.filter(is_featured=True, status="Published").order_by("-updated_at")
    posts = Blog.objects.filter( is_featured=False, status="Published",).order_by("-created_at")
    recent_posts = Blog.objects.filter(status="Published").order_by("-created_at")[:3]
    about=About.objects.first()
    context = { "featured_posts": featured_posts, "posts": posts, "recent_posts": recent_posts, "about": about, }
    return render(request, "blog_app/index.html", context=context)


def posts_by_category(request, category_id):
    posts = Blog.objects.filter(status="Published", category=category_id)
    
    try:
        category = Category.objects.get(id=category_id)
    except Category.DoesNotExist:
        messages.error(request, "Category does not exist.")
        return render( request, "blog_app/posts_by_category.html")

    context = { "posts": posts, "category": category, "active_category_id": category.id,}
    return render(request, "blog_app/posts_by_category.html", context=context)

def blogs(request, slug):
    single_blog=get_object_or_404(Blog, slug=slug, status="Published")
    comments = single_blog.comments.select_related("user")
    return render( request, "blog_app/blogs.html", context={ "single_blog": single_blog, "categories": Category.objects.all(), "comments": comments, "comment_form": CommentForm(),},)


@login_required(login_url="login")
@require_POST
def add_comment(request, slug):
    post = get_object_or_404(Blog, slug=slug, status="Published")
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.blog = post
        comment.user = request.user
        comment.save()
        messages.success(request, "Comment added.")
    else:
        messages.error(request, "Comment cannot be empty and must be 2000 characters or fewer.")
    return redirect("blogs", slug=post.slug)


@login_required(login_url="login")
def edit_comment(request, comment_id):
    comment = get_object_or_404( Comment.objects.select_related("blog"), pk=comment_id, user=request.user, )
    form = CommentForm(request.POST or None, instance=comment)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Comment updated.")
        return redirect("blogs", slug=comment.blog.slug)
    return render(request, "blog_app/comment_form.html", {"form": form, "comment": comment})


@login_required(login_url="login")
@require_POST
def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment.objects.select_related("blog"), pk=comment_id)
    if comment.user_id != request.user.id and comment.blog.author_id != request.user.id:
        raise PermissionDenied
    post_slug = comment.blog.slug
    comment.delete()
    messages.success(request, "Comment deleted.")
    return redirect("blogs", slug=post_slug)


def _matching_published_posts(query):
    return (
        Blog.objects.filter(status="Published")
        .filter(
            Q(title__icontains=query)
            | Q(short_description__icontains=query)
            | Q(blog_body__icontains=query)
            | Q(category__category_name__icontains=query)
        )
        .order_by("-created_at")
    )


def search_posts(request):
    query = request.GET.get("q", "").strip()
    posts = _matching_published_posts(query) if query else Blog.objects.none()
    return render( request, "blog_app/search_results.html", {"query": query, "posts": posts},)


def search_suggestions(request):
    query = request.GET.get("q", "").strip()
    posts = _matching_published_posts(query)[:8] if len(query) >= 2 else []
    return JsonResponse(
        {
            "results": [
                {
                    "title": post.title,
                    "url": reverse("blogs", args=[post.slug]),
                    "description": post.short_description[:160],
                }
                for post in posts
            ]
        }
    )

def registerView(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = RegistrationForm(
        request.POST if request.method == "POST" else None
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Registration successful. You can now log in.")
        return redirect("login")

    return render(request, "blog_app/register.html", {"form": form})


def loginView(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = LoginForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"]
        usernames = list(
            User.objects.filter(email__iexact=email).values_list("username", flat=True)[:2]
        )
        user = None
        if len(usernames) == 1:
            user = authenticate(
                request,
                username=usernames[0],
                password=form.cleaned_data["password"],
            )

        if user is not None:
            login(request, user)
            next_url = request.POST.get("next") or request.GET.get("next")
            if next_url and url_has_allowed_host_and_scheme( next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure(),):
                return redirect(next_url)
            return redirect("dashboard")

        form.add_error(None, "Invalid email or password.")

    return render(request, "blog_app/login.html", {"form": form})


@require_POST
def logoutView(request):
    logout(request)
    return redirect("home")
