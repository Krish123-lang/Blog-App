from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name="home"),
    path('category/<int:category_id>/', views.posts_by_category, name="posts_by_category"),
    path('<slug:slug>/', views.blogs, name="blogs"),
]
