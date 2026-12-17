from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import BlogPost


class BlogTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", password="pw-alice")
        self.bob = User.objects.create_user("bob", password="pw-bob")
        self.post = BlogPost.objects.create(
            title="First", text="hello", author=self.alice
        )

    def test_index_shows_posts_newest_first(self):
        BlogPost.objects.create(title="Second", text="world", author=self.alice)
        response = self.client.get(reverse("blogs:index"))
        self.assertEqual(response.status_code, 200)
        titles = [p.title for p in response.context["posts"]]
        self.assertEqual(titles, ["Second", "First"])

    def test_index_is_public(self):
        response = self.client.get(reverse("blogs:index"))
        self.assertContains(response, "First")

    def test_new_post_requires_login(self):
        response = self.client.get(reverse("blogs:new_post"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_logged_in_user_can_create_post(self):
        self.client.login(username="bob", password="pw-bob")
        response = self.client.post(
            reverse("blogs:new_post"), {"title": "By Bob", "text": "hi"}
        )
        self.assertEqual(response.status_code, 302)
        post = BlogPost.objects.get(title="By Bob")
        self.assertEqual(post.author, self.bob)

    def test_edit_requires_login(self):
        response = self.client.get(reverse("blogs:edit_post", args=[self.post.pk]))
        self.assertEqual(response.status_code, 302)

    def test_owner_can_edit(self):
        self.client.login(username="alice", password="pw-alice")
        response = self.client.post(
            reverse("blogs:edit_post", args=[self.post.pk]),
            {"title": "Edited", "text": "new"},
        )
        self.assertEqual(response.status_code, 302)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Edited")

    def test_other_user_cannot_edit(self):
        self.client.login(username="bob", password="pw-bob")
        response = self.client.post(
            reverse("blogs:edit_post", args=[self.post.pk]),
            {"title": "Hacked", "text": "bad"},
        )
        self.assertEqual(response.status_code, 403)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "First")
