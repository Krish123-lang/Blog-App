from django.test import SimpleTestCase
from .models import Blog


class BlogStatusTests(SimpleTestCase):
    def test_published_status_accepts_admin_form_value(self):
        status_field = Blog._meta.get_field("status")

        self.assertEqual(status_field.clean("1", None), "1")
