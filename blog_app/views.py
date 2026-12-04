from django.http import HttpResponse
from django.shortcuts import render
from django.contrib import messages
from blog_app.models import Blog, Category

# Create your views here.


def index(request):
    categories = Category.objects.all()
    featured_posts = Blog.objects.filter(is_featured=True, status="Published").order_by("-updated_at")
    posts = Blog.objects.filter(is_featured=False, status="Published")
    context = {
        "categories": categories,
        "featured_posts": featured_posts,
        "posts": posts
    }
    return render(request, "blog_app/index.html", context=context)


def posts_by_category(request, category_id):
    posts = Blog.objects.filter(status="Published", category=category_id)
    categories = Category.objects.all()
    
    try:
        category = Category.objects.get(id=category_id)
    except Category.DoesNotExist:
        messages.error(request, "Category does not exist.")
        return render(
            request,
            "blog_app/posts_by_category.html",
            context={"categories": categories},
        )

    context = {
        "posts": posts,
        "category": category,
        "categories": categories,
    }
    return render(request, "blog_app/posts_by_category.html", context=context)
