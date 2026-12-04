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

        self.assertIn('<body class="d-flex flex-column min-vh-100">', html)
        self.assertIn('<div class="flex-grow-1">', html)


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


class AuthenticationFlowTests(TestCase):
    password = "Strong-Unique-Passphrase-9842!"

    def test_registration_creates_user_and_redirects_to_login(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "newmember",
                "email": "newmember@example.com",
                "password1": self.password,
                "password2": self.password,
            },
        )

        user = User.objects.get(username="newmember")
        self.assertTrue(user.check_password(self.password))
        self.assertRedirects(
            response,
            reverse("login"),
            fetch_redirect_response=False,
        )
        self.assertContains(self.client.get(reverse("login")), "Registration successful")

    def test_registration_rejects_duplicate_email_case_insensitively(self):
        User.objects.create_user(
            username="existingmember",
            email="member@example.com",
            password=self.password,
        )

        response = self.client.post(
            reverse("register"),
            {
                "username": "anothermember",
                "email": "MEMBER@example.com",
                "password1": self.password,
                "password2": self.password,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "An account with this email already exists.")
        self.assertFalse(User.objects.filter(username="anothermember").exists())

    def test_login_authenticates_by_email(self):
        User.objects.create_user(
            username="loginmember",
            email="member@example.com",
            password=self.password,
        )

        response = self.client.post(
            reverse("login"),
            {"email": "MEMBER@example.com", "password": self.password},
        )

        self.assertRedirects(response, reverse("home"))
        self.assertIn("_auth_user_id", self.client.session)

    def test_login_rejects_invalid_password(self):
        User.objects.create_user(
            username="loginmember",
            email="member@example.com",
            password=self.password,
        )

        response = self.client.post(
            reverse("login"),
            {"email": "member@example.com", "password": "wrong-password"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid email or password.")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_requires_post_and_clears_session(self):
        user = User.objects.create_user(
            username="logoutmember",
            email="member@example.com",
            password=self.password,
        )
        self.client.force_login(user)

        get_response = self.client.get(reverse("logout"))
        self.assertEqual(get_response.status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)

        post_response = self.client.post(reverse("logout"))
        self.assertRedirects(post_response, reverse("home"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_authenticated_header_posts_logout_with_csrf(self):
        user = User.objects.create_user(username="headeruser")
        self.client.force_login(user)

        response = self.client.get(reverse("home"))

        self.assertContains(response, 'action="/logout/"')
        self.assertContains(response, 'method="post"')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')


class BlogSearchTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(username="search-author")
        self.category = Category.objects.create(category_name="Search")

    def create_post(self, title, body, status="Published"):
        return Blog.objects.create(
            title=title,
            slug=title.lower().replace(" ", "-"),
            category=self.category,
            author=self.author,
            short_description="Post description",
            blog_body=body,
            status=status,
        )

    def test_suggestions_search_published_post_content(self):
        title_match = self.create_post("Django guide", "Web development")
        body_match = self.create_post("Writing guide", "Learn Django search")
        self.create_post("Django draft", "Hidden content", status="Draft")

        response = self.client.get(reverse("search_suggestions"), {"q": "django"})

        self.assertEqual(response.status_code, 200)
        results = response.json()["results"]
        self.assertEqual(
            {result["title"] for result in results},
            {title_match.title, body_match.title},
        )
        self.assertEqual(
            {result["url"] for result in results},
            {
                reverse("blogs", args=[title_match.slug]),
                reverse("blogs", args=[body_match.slug]),
            },
        )

    def test_search_page_shows_matching_published_posts(self):
        matching_post = self.create_post("Django guide", "Web development")
        self.create_post("Other guide", "Unrelated content")
        self.create_post("Django draft", "Hidden content", status="Draft")

        response = self.client.get(reverse("search_posts"), {"q": "django"})

        self.assertContains(response, matching_post.title)
        self.assertNotContains(response, "Other guide")
        self.assertNotContains(response, "Django draft")

    def test_suggestions_wait_for_two_characters(self):
        response = self.client.get(reverse("search_suggestions"), {"q": "d"})

        self.assertEqual(response.json(), {"results": []})

    def test_suggestions_match_category_name(self):
        post = self.create_post("Technology guide", "Unrelated content")

        response = self.client.get(reverse("search_suggestions"), {"q": "search"})

        self.assertEqual(
            [result["title"] for result in response.json()["results"]],
            [post.title],
        )


class BlogDetailSidebarTests(TestCase):
    def test_blog_detail_renders_right_sidebar_and_category_link(self):
        author = User.objects.create_user(username="sidebar-author")
        category = Category.objects.create(category_name="Technology")
        post = Blog.objects.create(
            title="Sidebar post",
            slug="sidebar-post",
            category=category,
            author=author,
            short_description="Post description",
            blog_body="Post body",
            status="Published",
        )

        response = self.client.get(reverse("blogs", args=[post.slug]))

        self.assertContains(response, 'class="blog-layout"')
        self.assertContains(response, 'class="sidebar"')
        self.assertContains(response, 'id="theme-toggle"')
        self.assertContains(response, 'id="header-search-results"')
        self.assertContains(response, 'data-suggestions-url="/search/suggestions/"')
        self.assertContains(response, "Search")
        self.assertContains(response, "Categories")
        self.assertContains(response, "var(--bs-bg-1)")
        self.assertContains(response, "color: var(--bs-link-color)")
        self.assertContains(
            response,
            f'href="{reverse("posts_by_category", args=[category.pk])}"',
        )


class CategoryPostPageTests(TestCase):
    def test_sidebar_links_and_category_active_state(self):
        author = User.objects.create_user(username="navigation-author")
        category = Category.objects.create(category_name="Technology")
        post = Blog.objects.create(
            title="Recent post",
            slug="recent-post",
            category=category,
            author=author,
            short_description="Post description",
            blog_body="Post body",
            status="Published",
        )
        post_url = reverse("blogs", args=[post.slug])

        home_response = self.client.get(reverse("home"))
        home_html = home_response.content.decode()
        self.assertEqual(home_html.count("nav-link theme-inverse active"), 0)
        self.assertEqual(home_html.count(f'href="{post_url}"'), 2)
        self.assertEqual(home_response.context["recent_posts"].count(), 1)
        self.assertContains(home_response, 'href="https://github.com/"')
        self.assertContains(home_response, 'href="https://www.linkedin.com/"')
        self.assertContains(home_response, 'href="https://www.facebook.com/"')

        category_response = self.client.get(
            reverse("posts_by_category", args=[category.pk])
        )
        self.assertEqual(
            category_response.content.decode().count("nav-link theme-inverse active"),
            1,
        )

    def test_blog_category_badge_opens_all_posts_in_category(self):
        author = User.objects.create_user(username="category-author")
        category = Category.objects.create(category_name="Technology")
        other_category = Category.objects.create(category_name="Travel")
        first_post = Blog.objects.create(
            title="First technology post",
            slug="first-technology-post",
            category=category,
            author=author,
            short_description="First description",
            blog_body="First body",
            status="Published",
        )
        second_post = Blog.objects.create(
            title="Second technology post",
            slug="second-technology-post",
            category=category,
            author=author,
            short_description="Second description",
            blog_body="Second body",
            status="Published",
        )
        Blog.objects.create(
            title="Travel post",
            slug="travel-post",
            category=other_category,
            author=author,
            short_description="Travel description",
            blog_body="Travel body",
            status="Published",
        )
        category_url = reverse("posts_by_category", args=[category.pk])

        detail_response = self.client.get(reverse("blogs", args=[first_post.slug]))
        self.assertContains(detail_response, f'href="{category_url}"')

        category_response = self.client.get(category_url)
        self.assertContains(category_response, first_post.title)
        self.assertContains(category_response, second_post.title)
        self.assertNotContains(category_response, "Travel post")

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

    def test_category_navigation_remains_when_category_is_missing(self):
        category = Category.objects.create(category_name="Technology")
        category_url = reverse("posts_by_category", args=[999])
        available_category_url = reverse("posts_by_category", args=[category.pk])

        response = self.client.get(category_url)

        self.assertContains(response, "Category does not exist.")
        self.assertContains(response, f'href="{available_category_url}"')
