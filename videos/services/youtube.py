import re
from urllib.parse import parse_qs, urlparse

import requests
from django.conf import settings


# Error Handling Classes
class YouTubeError(Exception):
    """Base exception for YouTube integration errors."""


class InvalidYouTubeURLError(YouTubeError):
    """Raised when a supplied URL is not a supported YOUTube video URL"""


class YouTubeAPIError(YouTubeError):
    """Raised when YouTube Data API returns an error."""


# Supported YOUTube domains
YOUTUBE_DOMAINS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
    "www.youtu.be",
    "youtube-nocookie.com",
    "www.youtube-nocookie.com",
}

# Standard YouTube video IDs contain 11 characters.
VIDEO_ID_PATTERN = re.compile(r"^[a-zA-Z0-9_-]{11}$")

YOUTUBE_API_URL = "https://www.googleapis.com/youtube/v3/videos"


# Get video Id
def extract_video_id(url: str) -> str:
    """
    Extract a YouTube video ID from a supported URL.

    Supported formats:

    https://www.youtube.com/watch?v=VIDEO_ID
    https://youtu.be/VIDEO_ID
    https://www.youtube.com/shorts/VIDEO_ID
    https://www.youtube.com/embed/VIDEO_ID
    https://www.youtube.com/live/VIDEO_ID
    """

    if not isinstance(url, str) or not url.strip():
        raise InvalidYouTubeURLError("Please provide a YouTube URL.")

    url = url.strip()

    # Support URLs pasted without an explicit scheme.
    if "://" not in url:
        url = f"https://{url}"

    parsed_url = urlparse(url)

    domain = (parsed_url.hostname or "").lower()

    if parsed_url.scheme not in {"http", "https"}:
        raise InvalidYouTubeURLError("Invalid URL protocol.")

    if domain not in YOUTUBE_DOMAINS:
        raise InvalidYouTubeURLError("This is not a supported YouTube URL.")

    video_id = None

    if domain in {"youtu.be", "www.youtu.be"}:
        video_id = parsed_url.path.strip("/").split("/")[0]
    elif parsed_url.path == "/watch":
        query_params = parse_qs(parsed_url.query)
        video_id = query_params.get("v", [None])[0]
    else:
        path_parts = parsed_url.path.strip("/").split("/")

        if len(path_parts) >= 2 and path_parts[0] in {"shorts", "embed", "live"}:
            video_id = path_parts[1]

    if not video_id or not VIDEO_ID_PATTERN.fullmatch(video_id):
        raise InvalidYouTubeURLError("Could not extract a valid YouTube video ID.")

    return video_id


# Get video metadata
def get_video_metadata(video_id: str) -> dict:
    """
    Retrieve public YouTube video metadata using YouTube Data API v3.

    Returns normalized metadata as a Python dictionary.
    """

    if not VIDEO_ID_PATTERN.fullmatch(video_id):
        raise InvalidYouTubeURLError("Invalid YouTube video ID.")

    api_key = settings.YOUTUBE_API_KEY

    if not api_key:
        raise YouTubeAPIError("YouTube API key is not configured.")

    try:
        response = requests.get(
            YOUTUBE_API_URL,
            params={
                "part": "snippet,contentDetails,statistics",
                "id": video_id,
                "key": api_key,
            },
            timeout=15,
        )
        response.raise_for_status()

        data = response.json()

    except requests.exceptions.Timeout as exc:
        raise YouTubeAPIError("YouTube API request timed out.") from exc

    except requests.exceptions.RequestException as exc:
        raise YouTubeAPIError("Unable to communicate with YouTube API.") from exc

    except ValueError as exc:
        raise YouTubeAPIError("YouTube returned an invalid response.") from exc

    # Handle unsuccessful API responses.
    if not data.get("items"):
        raise YouTubeAPIError("Video not found or unavailable.")

    video = data["items"][0]

    snippet = video.get("snippet", {})
    statistics = video.get("statistics", {})
    content_details = video.get("contentDetails", {})

    thumbnails = snippet.get("thumbnails", {})

    # Select the best available thumbnail.
    thumbnail = (
        thumbnails.get("maxres")
        or thumbnails.get("standard")
        or thumbnails.get("high")
        or thumbnails.get("medium")
        or thumbnails.get("default")
        or {}
    )

    return {
        "video_id": video.get("id"),
        "title": snippet.get("title", ""),
        "description": snippet.get("description", ""),
        "channel_id": snippet.get("channelId", ""),
        "channel_title": snippet.get("channelTitle", ""),
        "published_at": snippet.get("publishedAt"),
        "category_id": snippet.get("categoryId"),
        "tags": snippet.get("tags", []),
        "thumbnail_url": thumbnail.get("url", ""),
        "duration": content_details.get("duration", ""),
        "definition": content_details.get("definition", ""),
        "caption_available": (content_details.get("caption") == "true"),
        "view_count": int(statistics.get("viewCount", 0)),
        "like_count": int(statistics.get("likeCount", 0)),
        "comment_count": int(statistics.get("commentCount", 0)),
        "youtube_url": (f"https://www.youtube.com/watch?v={video.get('id')}"),
    }
