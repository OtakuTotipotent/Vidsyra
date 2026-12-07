from django.test import SimpleTestCase
from django.urls import reverse

from .utils.youtube import extract_youtube_video_id


class PageRenderingTests(SimpleTestCase):
    def test_homepage_renders(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "Unlock the Intelligence Behind Every Video",
        )

    def test_homepage_initially_has_no_validated_video(self):
        response = self.client.get(reverse("home"))
        self.assertFalse(response.context["link_validated"])
        self.assertIsNone(response.context["youtube_video_id"])

    def test_articles_page_renders(self):
        response = self.client.get(reverse("articles"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Explore. Discover.")

    def test_article_details_preview_renders(self):
        response = self.client.get(reverse("article-details"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "Understanding Artificial Intelligence",
        )

    def test_slug_article_route_renders_preview(self):
        response = self.client.get(reverse("article-detail", args=["sample-article"]))
        self.assertEqual(response.status_code, 200)

    def test_about_page_renders(self):
        response = self.client.get(reverse("about"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "About Vidsyra")
        self.assertContains(response, 'id="contact"')

    def test_login_and_signup_pages_render_without_submitting_credentials(self):
        login_response = self.client.get(reverse("login"))
        signup_response = self.client.get(reverse("signup"))

        self.assertEqual(login_response.status_code, 200)
        self.assertEqual(signup_response.status_code, 200)

        self.assertContains(login_response, "Sign-in is not active yet")
        self.assertContains(signup_response, "registration is not active yet")


class YouTubeUrlValidationTests(SimpleTestCase):
    VIDEO_ID = "dQw4w9WgXcQ"

    def test_extracts_watch_url(self):
        url = f"https://www.youtube.com/watch?v={self.VIDEO_ID}&t=42s"
        self.assertEqual(extract_youtube_video_id(url), self.VIDEO_ID)

    def test_extracts_short_url(self):
        self.assertEqual(
            extract_youtube_video_id(f"https://youtu.be/{self.VIDEO_ID}?si=share"),
            self.VIDEO_ID,
        )

    def test_extracts_shorts_and_embed_urls(self):
        self.assertEqual(
            extract_youtube_video_id(f"https://youtube.com/shorts/{self.VIDEO_ID}"),
            self.VIDEO_ID,
        )

        self.assertEqual(
            extract_youtube_video_id(
                f"https://www.youtube-nocookie.com/embed/{self.VIDEO_ID}"
            ),
            self.VIDEO_ID,
        )

    def test_rejects_non_youtube_domains(self):
        with self.assertRaises(ValueError):
            extract_youtube_video_id("https://example.com/watch?v=dQw4w9WgXcQ")

    def test_rejects_malformed_video_ids(self):
        with self.assertRaises(ValueError):
            extract_youtube_video_id("https://youtu.be/too-short")

    def test_homepage_post_validates_and_previews_youtube_video(self):
        response = self.client.post(
            reverse("home"),
            {"link": f"https://youtu.be/{self.VIDEO_ID}"},
        )

        self.assertEqual(response.status_code, 200)

        self.assertTrue(
            response.context["link_validated"],
            msg=(
                "Homepage did not validate the submitted URL. "
                f"Error: {response.context.get('error', 'No error provided.')}"
            ),
        )

        self.assertEqual(
            response.context["youtube_video_id"],
            self.VIDEO_ID,
        )

        self.assertContains(response, f"/embed/{self.VIDEO_ID}")

    def test_homepage_post_reports_invalid_video_url(self):
        response = self.client.post(
            reverse("home"),
            {"link": "https://example.com/not-a-youtube-video"},
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            "does not look like a supported YouTube video URL",
        )
