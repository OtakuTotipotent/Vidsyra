from django.test import SimpleTestCase

from videos.services.video import parse_youtube_duration
from videos.services.youtube import (
    InvalidYouTubeURLError,
    extract_video_id,
)


class YouTubeURLTests(SimpleTestCase):
    def test_standard_youtube_url(self):
        url = "https://www.youtube.com/watch?v=abcdefghijk"

        self.assertEqual(
            extract_video_id(url),
            "abcdefghijk",
        )

    def test_short_url(self):
        url = "https://youtu.be/abcdefghijk"

        self.assertEqual(
            extract_video_id(url),
            "abcdefghijk",
        )

    def test_shorts_url(self):
        url = "https://www.youtube.com/shorts/abcdefghijk"

        self.assertEqual(
            extract_video_id(url),
            "abcdefghijk",
        )

    def test_embed_url(self):
        url = "https://www.youtube.com/embed/abcdefghijk"

        self.assertEqual(
            extract_video_id(url),
            "abcdefghijk",
        )

    def test_invalid_domain(self):
        with self.assertRaises(InvalidYouTubeURLError):
            extract_video_id("https://example.com/video")

    def test_invalid_video_id(self):
        with self.assertRaises(InvalidYouTubeURLError):
            extract_video_id("https://www.youtube.com/watch?v=invalid")

    def test_empty_url(self):
        with self.assertRaises(InvalidYouTubeURLError):
            extract_video_id("")


class YouTubeDurationTests(SimpleTestCase):
    def test_minutes_and_seconds(self):
        self.assertEqual(parse_youtube_duration("PT12M30S"), 750)

    def test_hours_minutes_and_seconds(self):
        self.assertEqual(parse_youtube_duration("PT1H2M3S"), 3723)

    def test_days(self):
        self.assertEqual(parse_youtube_duration("P1DT2H"), 93600)

    def test_zero_duration(self):
        self.assertEqual(parse_youtube_duration("PT0S"), 0)

    def test_invalid_duration(self):
        self.assertIsNone(parse_youtube_duration("invalid"))
