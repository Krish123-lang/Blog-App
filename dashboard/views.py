from django.shortcuts import render
from blog_app.models import Blog, Category
from django.contrib.auth.decorators import login_required
# Create your views here.


@login_required(login_url='login')
def dashboard(request):
    category_count = Category.objects.all().count()
    post_count = Blog.objects.all().count()
    return render(request, 'dashboard/dashboard.html', {'category_count': category_count, 'post_count': post_count})


def category_list(request):
    categories = Category.objects.all()
    return render(request, 'dashboard/category_list.html', {'categories': categories})
