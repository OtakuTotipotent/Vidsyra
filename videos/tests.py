from unittest.mock import MagicMock, patch

from django.test import SimpleTestCase, TestCase

from videos.models import Video, VideoTranscript
from videos.services.transcript import (
    TranscriptUnavailableError,
    fetch_and_save_transcript,
)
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


class NoTranscriptFound(Exception):
    pass


class YouTubeTranscriptTests(TestCase):
    def setUp(self):
        self.video = Video.objects.create(
            youtube_id="abcdefghijk",
            url="https://www.youtube.com/watch?v=abcdefghijk",
            title="Test Video",
        )

    def create_mock_api(self):
        transcript = MagicMock()
        transcript.language_code = "en"
        transcript.is_generated = True

        fetched = MagicMock()
        fetched.to_raw_data.return_value = [
            {"text": "Hello everyone.", "start": 0, "duration": 2},
            {"text": "Welcome to the video.", "start": 2, "duration": 3},
        ]

        transcript.fetch.return_value = fetched

        transcript_list = MagicMock()
        transcript_list.find_transcript.return_value = transcript

        api = MagicMock()
        api.list.return_value = transcript_list

        return api, transcript_list

    @patch("videos.services.transcript.YouTubeTranscriptApi")
    def test_retrieves_and_saves_transcript(self, api_class):
        api, _ = self.create_mock_api()
        api_class.return_value = api

        transcript = fetch_and_save_transcript(self.video)

        self.assertEqual(transcript.video, self.video)
        self.assertEqual(transcript.language_code, "en")
        self.assertEqual(transcript.source, "youtube_generated")
        self.assertEqual(
            transcript.text,
            "Hello everyone.\nWelcome to the video.",
        )

    @patch("videos.services.transcript.YouTubeTranscriptApi")
    def test_does_not_create_duplicate_transcripts(self, api_class):
        api, _ = self.create_mock_api()
        api_class.return_value = api

        fetch_and_save_transcript(self.video)
        fetch_and_save_transcript(self.video)

        self.assertEqual(
            VideoTranscript.objects.filter(video=self.video).count(),
            1,
        )

    @patch("videos.services.transcript.YouTubeTranscriptApi")
    def test_translates_available_language_to_english(self, api_class):
        api = MagicMock()
        api_class.return_value = api

        source_transcript = MagicMock()
        source_transcript.is_translatable = True

        translated_transcript = MagicMock()
        translated_transcript.is_generated = False

        source_transcript.translate.return_value = translated_transcript

        fetched = MagicMock()
        fetched.to_raw_data.return_value = [
            {"text": "This is the English translation.", "start": 0, "duration": 3},
        ]
        translated_transcript.fetch.return_value = fetched

        transcript_list = MagicMock()
        transcript_list.find_transcript.side_effect = NoTranscriptFound()
        transcript_list.__iter__.return_value = iter([source_transcript])
        api.list.return_value = transcript_list

        transcript = fetch_and_save_transcript(self.video)

        self.assertEqual(transcript.language_code, "en")
        self.assertEqual(
            transcript.text,
            "This is the English translation.",
        )
        self.assertEqual(transcript.source, "youtube_translated")
        source_transcript.translate.assert_called_once_with("en")

    @patch("videos.services.transcript.YouTubeTranscriptApi")
    def test_raises_error_when_no_transcript_exists(self, api_class):
        api, transcript_list = self.create_mock_api()
        api_class.return_value = api

        transcript_list.find_transcript.side_effect = NoTranscriptFound()
        transcript_list.__iter__.return_value = iter([])

        with self.assertRaises(TranscriptUnavailableError):
            fetch_and_save_transcript(self.video)
