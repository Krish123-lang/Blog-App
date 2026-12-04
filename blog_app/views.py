from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.contrib import messages
from blog_app.models import Blog, Category

# Create your views here.


def index(request):
    featured_posts = Blog.objects.filter(is_featured=True, status="Published").order_by("-updated_at")
    posts = Blog.objects.filter(is_featured=False, status="Published")
    context = {
        "featured_posts": featured_posts,
        "posts": posts
    }
    return render(request, "blog_app/index.html", context=context)


def posts_by_category(request, category_id):
    posts = Blog.objects.filter(status="Published", category=category_id)
    
    try:
        category = Category.objects.get(id=category_id)
    except Category.DoesNotExist:
        messages.error(request, "Category does not exist.")
        return render( request, "blog_app/posts_by_category.html")

    context = {
        "posts": posts,
        "category": category,
    }
    return render(request, "blog_app/posts_by_category.html", context=context)

def blogs(request, slug):
    single_blog=get_object_or_404(Blog, slug=slug, status="Published")
    return render(
        request,
        "blog_app/blogs.html",
        context={
            "single_blog": single_blog,
            "categories": Category.objects.all(),
        },
    )