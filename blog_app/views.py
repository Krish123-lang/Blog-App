from django.shortcuts import render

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
