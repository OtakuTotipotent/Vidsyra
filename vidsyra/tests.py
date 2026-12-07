from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import (
    Article,
    ArticleSection,
    Bookmark,
    ProcessingJob,
    Video,
    VideoAnalysis,
    VideoRecommendation,
)
from .utils.youtube import extract_youtube_video_id


class PageRenderingTests(TestCase):
    def test_homepage_renders(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Unlock the Intelligence Behind Every Video")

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
        self.assertContains(response, "Understanding Artificial Intelligence")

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


class YouTubeUrlValidationTests(TestCase):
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
            msg=f"Homepage did not validate the submitted URL. Error: {response.context.get('error', 'No validation error was provided.')}",
        )
        self.assertEqual(response.context["youtube_video_id"], self.VIDEO_ID)
        self.assertContains(response, f"/embed/{self.VIDEO_ID}")

    def test_homepage_post_reports_invalid_video_url(self):
        response = self.client.post(
            reverse("home"),
            {"link": "https://example.com/not-a-youtube-video"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response, "does not look like a supported YouTube video URL"
        )


class DatabaseModelTests(TestCase):
    """Verify that the application models persist and retrieve related records."""

    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(
            username="modeltester",
            email="modeltester@example.com",
            password="Test-password-123!",
        )

        self.video = Video.objects.create(
            youtube_id="dQw4w9WgXcQ",
            url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            title="Test educational video",
            channel_title="Test channel",
            submitted_by=self.user,
        )

        self.article = Article.objects.create(
            source_video=self.video,
            created_by=self.user,
            title="Test article",
            slug="test-article",
            summary="A test article summary.",
            key_takeaways=["First takeaway", "Second takeaway"],
            tags=["testing", "education"],
        )

    def test_video_is_persisted_and_has_youtube_urls(self):
        video = Video.objects.get(youtube_id="dQw4w9WgXcQ")

        self.assertEqual(video.title, "Test educational video")
        self.assertIn("/embed/dQw4w9WgXcQ", video.embed_url)
        self.assertIn("watch?v=dQw4w9WgXcQ", video.watch_url)
        self.assertEqual(video.submitted_by, self.user)

    def test_article_and_ordered_sections_are_persisted(self):
        ArticleSection.objects.create(
            article=self.article,
            heading="Second section",
            content="Second section content.",
            position=2,
        )
        ArticleSection.objects.create(
            article=self.article,
            heading="Introduction",
            content="Introduction content.",
            position=1,
            section_type=ArticleSection.SectionType.INTRODUCTION,
        )

        article = Article.objects.get(slug="test-article")

        self.assertEqual(article.source_video, self.video)
        self.assertEqual(article.sections.count(), 2)
        self.assertEqual(article.sections.first().position, 1)
        self.assertEqual(article.key_takeaways[0], "First takeaway")

    def test_analysis_and_processing_job_are_persisted(self):
        analysis = VideoAnalysis.objects.create(
            video=self.video,
            status=VideoAnalysis.Status.COMPLETED,
            transcript_source=VideoAnalysis.TranscriptSource.USER,
            transcript="This is a sample transcript.",
            transcript_available=True,
            summary="A sample analysis.",
            topics=["technology", "education"],
            analyzed_at=None,
        )

        job = ProcessingJob.objects.create(
            video=self.video,
            requested_by=self.user,
            article=self.article,
            job_type=ProcessingJob.JobType.ARTICLE_GENERATION,
            status=ProcessingJob.Status.COMPLETED,
            progress=100,
            result_data={"article_slug": self.article.slug},
        )

        self.assertEqual(analysis.video, self.video)
        self.assertTrue(analysis.transcript_available)
        self.assertEqual(job.article, self.article)
        self.assertEqual(job.result_data["article_slug"], "test-article")

    def test_bookmark_and_video_recommendation_are_persisted(self):
        Bookmark.objects.create(user=self.user, article=self.article)

        recommended_video = Video.objects.create(
            youtube_id="9bZkp7q19f0",
            url="https://www.youtube.com/watch?v=9bZkp7q19f0",
            title="Recommended test video",
        )

        recommendation = VideoRecommendation.objects.create(
            source_video=self.video,
            recommended_video=recommended_video,
            rank=1,
            reason="Related educational topic.",
            recommendation_source="test",
        )

        self.assertTrue(
            Bookmark.objects.filter(
                user=self.user,
                article=self.article,
            ).exists()
        )
        self.assertEqual(recommendation.source_video, self.video)
        self.assertEqual(recommendation.recommended_video, recommended_video)
        self.assertEqual(self.video.recommendations.count(), 1)
