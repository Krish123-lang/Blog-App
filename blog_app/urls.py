from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name="home"),
    path('search/', views.search_posts, name="search_posts"),
    path('search/suggestions/', views.search_suggestions, name="search_suggestions"),
    path('category/<int:category_id>/', views.posts_by_category, name="posts_by_category"),
    path('<slug:slug>/', views.blogs, name="blogs"),
]
