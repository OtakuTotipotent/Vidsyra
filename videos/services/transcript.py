from youtube_transcript_api import YouTubeTranscriptApi

from videos.models import Video, VideoTranscript
from videos.services.youtube import YouTubeError

DEFAULT_LANGUAGES = ("en",)


# Handle errors
class TranscriptError(YouTubeError):
    """Base exception for transcript retrieval errors."""


class TranscriptUnavailableError(TranscriptError):
    """Raised when a video has no accessible transcript."""


class TranscriptRetrievalError(TranscriptError):
    """Raised when transcript retrieval fails."""


def _get_transcript_error(exc: Exception) -> TranscriptError:
    """Convert library exceptions into application-level errors."""

    exception_name = type(exc).__name__

    if exception_name in {"TranscriptsDisabled", "NoTranscriptFound"}:
        return TranscriptUnavailableError(
            "No accessible transcript was found for this video."
        )

    if exception_name in {
        "RequestBlocked",
        "IpBlocked",
        "PoTokenRequired",
    }:
        return TranscriptRetrievalError(
            "YouTube blocked the transcript request. Please try again later."
        )

    if exception_name == "VideoUnavailable":
        return TranscriptUnavailableError("This YouTube video is unavailable.")

    return TranscriptRetrievalError("Unable to retrieve this video's transcript.")


# Get transcript
def _retrieve_english_transcript(video_id: str):
    api = YouTubeTranscriptApi()

    try:
        transcript_list = api.list(video_id)

        # Prefer an original English transcript.
        try:
            transcript = transcript_list.find_transcript(["en"])
            source = (
                "youtube_generated" if transcript.is_generated else "youtube_manual"
            )

        except Exception as exc:
            if type(exc).__name__ != "NoTranscriptFound":
                raise

            # If English captions do not exist, try YouTube's
            # automatic translation feature.
            transcript = next(iter(transcript_list), None)

            if transcript is None or not transcript.is_translatable:
                raise TranscriptUnavailableError(
                    "This video has no English transcript or translatable captions."
                )

            transcript = transcript.translate("en")
            source = "youtube_translated"

        fetched = transcript.fetch()
        segments = fetched.to_raw_data()

        text = "\n".join(
            segment["text"].strip()
            for segment in segments
            if isinstance(segment.get("text"), str) and segment["text"].strip()
        )

        if not text:
            raise TranscriptUnavailableError(
                "The English transcript contains no readable text."
            )

        return {
            "language_code": "en",
            "text": text,
            "source": source,
        }

    except TranscriptError:
        raise

    except Exception as exc:
        exception_name = type(exc).__name__

        if exception_name in {
            "TranscriptsDisabled",
            "NoTranscriptFound",
            "VideoUnavailable",
        }:
            raise TranscriptUnavailableError(
                "An English transcript is unavailable for this video."
            ) from exc

        if exception_name in {"RequestBlocked", "IpBlocked", "PoTokenRequired"}:
            raise TranscriptRetrievalError(
                "YouTube blocked the transcript request. Please try again later."
            ) from exc

        raise TranscriptRetrievalError(
            "Unable to retrieve the English transcript."
        ) from exc


# Save transcript
def fetch_and_save_transcript(
    video: Video,
) -> VideoTranscript:
    """Retrieve and save an English transcript only."""

    transcript_data = _retrieve_english_transcript(video.youtube_id)

    transcript, _ = VideoTranscript.objects.update_or_create(
        video=video,
        language_code="en",
        defaults={
            "text": transcript_data["text"],
            "source": transcript_data["source"],
        },
    )

    return transcript
