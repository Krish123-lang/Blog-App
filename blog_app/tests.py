from datetime import datetime
from types import SimpleNamespace

from django.template.loader import render_to_string
from django.test import SimpleTestCase
from .models import Blog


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
