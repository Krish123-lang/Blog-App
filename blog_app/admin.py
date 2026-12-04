from django.contrib import admin
from blog_app.models import About, Blog, Category


class BlogAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'status', 'is_featured', 'created_at')
    list_filter = ('status', 'is_featured', 'category')
    search_fields = ('title', 'author__username', 'category__category_name')
    prepopulated_fields = {'slug': ('title',)}
    ordering = ('-created_at',)
    list_editable = ('status', 'is_featured')


admin.site.register(Category)
admin.site.register(Blog, BlogAdmin)
admin.site.register(About)