from unittest.mock import patch

from django.test import TestCase, override_settings

from articles.models import Article
from generation.models import GenerationJob
from generation.services.blog_generator import (
    BlogGenerationError,
    generate_blog,
)
from videos.models import Video, VideoTranscript


class BlogGenerationTests(TestCase):
    def setUp(self):
        self.video = Video.objects.create(
            youtube_id="abcdefghijk",
            url="https://www.youtube.com/watch?v=abcdefghijk",
            title="Understanding Artificial Intelligence",
            channel_title="Test Channel",
        )

        self.transcript = VideoTranscript.objects.create(
            video=self.video,
            language_code="en",
            text="Artificial intelligence allows computers to perform tasks.",
            source="youtube_manual",
        )

        self.generated_data = {
            "title": "Understanding Artificial Intelligence",
            "category": "Technology",
            "summary": "An introduction to artificial intelligence.",
            "introduction": "Artificial intelligence is transforming technology.",
            "key_takeaways": [
                "AI enables computers to perform intelligent tasks.",
                "Machine learning is a branch of AI.",
            ],
            "sections": [
                {
                    "heading": "What is AI?",
                    "content": "AI enables machines to perform intelligent tasks.",
                },
            ],
            "tags": ["AI", "Technology"],
        }

    @override_settings(OPENROUTER_MODEL="openrouter/free")
    @patch("generation.services.blog_generator.generate_json")
    def test_generates_and_saves_article(self, mock_generate):
        mock_generate.return_value = self.generated_data

        article = generate_blog(
            video=self.video,
            transcript=self.transcript,
        )

        self.assertIsInstance(article, Article)
        self.assertEqual(article.status, Article.Status.DRAFT)
        self.assertEqual(article.source_video, self.video)

        job = GenerationJob.objects.get(article=article)

        self.assertEqual(job.status, GenerationJob.Status.SUCCEEDED)
        self.assertEqual(job.provider, "openrouter")
        self.assertEqual(job.model_name, "openrouter/free")

    @patch("generation.services.blog_generator.generate_json")
    def test_rejects_non_english_transcript(self, mock_generate):
        self.transcript.language_code = "hi"
        self.transcript.save()

        with self.assertRaises(BlogGenerationError):
            generate_blog(self.video, self.transcript)

        mock_generate.assert_not_called()
        self.assertEqual(GenerationJob.objects.count(), 0)
