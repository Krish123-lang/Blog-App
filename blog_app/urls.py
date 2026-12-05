from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name="home"),
    path('search/', views.search_posts, name="search_posts"),
    path('search/suggestions/', views.search_suggestions, name="search_suggestions"),
    path('category/<int:category_id>/', views.posts_by_category, name="posts_by_category"),
    path('blogs/<slug:slug>/', views.blogs, name="blogs"),
    path('blogs/<slug:slug>/comments/', views.add_comment, name="add_comment"),
    path('comments/<int:comment_id>/edit/', views.edit_comment, name="edit_comment"),
    path('comments/<int:comment_id>/delete/', views.delete_comment, name="delete_comment"),

    # Authentication
    path('register/', views.registerView, name="register"),
    path('login/', views.loginView, name="login"),
    path('logout/', views.logoutView, name="logout"),
]
