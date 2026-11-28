from collections.abc import Sequence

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
def _retrieve_transcript(video_id: str, languages: Sequence[str]):
    """Retrieve the preferred transcript, falling back to an available language."""

    api = YouTubeTranscriptApi()

    try:
        transcript_list = api.list(video_id)

        try:
            transcript = transcript_list.find_transcript(list(languages))

        except Exception as exc:
            if type(exc).__name__ != "NoTranscriptFound":
                raise

            # Use the first available original-language transcript.
            transcript = next(iter(transcript_list), None)

        if transcript is None:
            raise TranscriptUnavailableError(
                "No accessible transcript was found for this video."
            )

        fetched_transcript = transcript.fetch()
        segments = fetched_transcript.to_raw_data()

    except TranscriptError:
        raise

    except Exception as exc:
        raise _get_transcript_error(exc) from exc

    text = "\n".join(
        segment["text"].strip()
        for segment in segments
        if isinstance(segment.get("text"), str) and segment["text"].strip()
    )

    if not text:
        raise TranscriptUnavailableError(
            "The retrieved transcript contains no readable text."
        )

    source = "youtube_generated" if transcript.is_generated else "youtube_manual"

    return {
        "language_code": transcript.language_code,
        "text": text,
        "source": source,
    }


# Save transcript
def fetch_and_save_transcript(
    video: Video,
    languages: Sequence[str] = DEFAULT_LANGUAGES,
) -> VideoTranscript:
    """Retrieve and persist a video's transcript."""

    if not languages or isinstance(languages, str):
        raise ValueError("Provide at least one preferred language code.")

    transcript_data = _retrieve_transcript(
        video.youtube_id,
        languages,
    )

    transcript, _ = VideoTranscript.objects.update_or_create(
        video=video,
        language_code=transcript_data["language_code"],
        defaults={
            "text": transcript_data["text"],
            "source": transcript_data["source"],
        },
    )

    return transcript
