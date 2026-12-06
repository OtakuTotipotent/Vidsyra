"""Safe parsing helpers for supported YouTube video URLs."""

import re
from urllib.parse import parse_qs, urlparse

_VIDEO_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")
_YOUTUBE_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtube-nocookie.com",
    "www.youtube-nocookie.com",
}


def extract_youtube_video_id(raw_url: str) -> str:
    """Return the 11-character video ID from a supported YouTube URL.

    Accepted URL forms include watch links, youtu.be links, embeds, Shorts,
    and YouTube Live links. This helper validates URL shape only; it does not
    contact YouTube or verify that the video is public or still available.
    """
    value = (raw_url or "").strip()
    if not value or len(value) > 2048:
        raise ValueError("Enter a valid YouTube video URL.")

    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Use a complete YouTube URL beginning with https://.")

    host = parsed.hostname.lower().rstrip(".")
    candidate = None

    if host == "youtu.be":
        candidate = parsed.path.strip("/").split("/", 1)[0]
    elif host in _YOUTUBE_HOSTS:
        if parsed.path == "/watch":
            candidate = parse_qs(parsed.query).get("v", [None])[0]
        else:
            path_parts = [part for part in parsed.path.split("/") if part]
            if len(path_parts) >= 2 and path_parts[0] in {
                "embed",
                "shorts",
                "live",
                "v",
            }:
                candidate = path_parts[1]

    if not candidate or not _VIDEO_ID_PATTERN.fullmatch(candidate):
        raise ValueError(
            "That link does not look like a supported YouTube video URL."
        )

    return candidate
