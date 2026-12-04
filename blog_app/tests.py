from datetime import datetime
from types import SimpleNamespace

from django.contrib.auth.models import User
from django.template.loader import render_to_string
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from .models import Blog, Category


class PageLayoutTests(SimpleTestCase):
    def test_footer_renders_after_main_content(self):
        html = render_to_string("blog_app/index.html", {"featured_posts": []})

        self.assertLess(html.index("<main"), html.index("<h1>Footer</h1>"))


class FeaturedPostImageTests(SimpleTestCase):
    def make_post(self, title, featured_image):
        post = SimpleNamespace(
            title=title,
            short_description="Example description",
            category=SimpleNamespace(category_name="Example"),
            author="Author",
            created_at=datetime(2026, 1, 1),
            featured_image=featured_image,
        )
        return post

    def render_posts(self, *posts):
        return render_to_string("blog_app/index.html", {"featured_posts": posts})

    def test_featured_image_is_rendered(self):
        html = self.render_posts(
            self.make_post("Hero post", SimpleNamespace(url="/media/hero-image.jpg")),
            self.make_post("Card post", SimpleNamespace(url="/media/card-image.jpg")),
        )

        self.assertIn('src="/media/hero-image.jpg"', html)
        self.assertIn("mask-image: linear-gradient", html)
        self.assertIn('fetchpriority="high"', html)
        self.assertIn('src="/media/card-image.jpg"', html)
        self.assertIn('alt="Card post"', html)
        self.assertIn('loading="lazy"', html)
        self.assertIn('decoding="async"', html)
        self.assertNotIn("Placeholder: Thumbnail", html)

    def test_placeholder_is_rendered_without_featured_image(self):
        html = self.render_posts(
            self.make_post("Hero post", None),
            self.make_post("Card post", None),
        )

        self.assertIn("Placeholder: Thumbnail", html)


class BlogStatusTests(SimpleTestCase):
    def test_published_status_choice_is_valid(self):
        status_field = Blog._meta.get_field("status")

        self.assertEqual(status_field.clean("Published", None), "Published")


class CategoryPostPageTests(TestCase):
    def test_category_navigation_opens_page_with_matching_posts(self):
        author = User.objects.create_user(username="author")
        category = Category.objects.create(category_name="Technology")
        post = Blog.objects.create(
            title="Category post",
            slug="category-post",
            category=category,
            author=author,
            short_description="Post description",
            blog_body="Post body",
            status="Published",
        )
        category_url = reverse("posts_by_category", args=[category.pk])

        home_response = self.client.get(reverse("home"))
        self.assertContains(home_response, f'href="{category_url}"')

        category_response = self.client.get(category_url)
        self.assertContains(category_response, post.title)
        self.assertContains(category_response, f'href="{category_url}"')
