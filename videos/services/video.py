import re

from django.utils.dateparse import parse_datetime

from videos.models import Video
from videos.services.youtube import (
    extract_video_id,
    get_video_metadata,
)

YOUTUBE_DURATION_PATTERN = re.compile(
    r"^P(?:(?P<days>\d+)D)?"
    r"(?:T(?:(?P<hours>\d+)H)?"
    r"(?:(?P<minutes>\d+)M)?"
    r"(?:(?P<seconds>\d+)S)?)?$"
)


def parse_youtube_duration(duration: str) -> int | None:
    """Convert an ISO 8601 YouTube duration into seconds."""

    if not isinstance(duration, str):
        return None

    match = YOUTUBE_DURATION_PATTERN.fullmatch(duration)
    if not match:
        return None

    parts = {key: int(value or 0) for key, value in match.groupdict().items()}

    return (
        parts["days"] * 86400
        + parts["hours"] * 3600
        + parts["minutes"] * 60
        + parts["seconds"]
    )


def fetch_and_save_video(url: str) -> Video:
    """Retrieve YouTube metadata and create or update its database record."""

    video_id = extract_video_id(url)
    metadata = get_video_metadata(video_id)

    published_at = parse_datetime(metadata["published_at"])

    video, _ = Video.objects.update_or_create(
        youtube_id=video_id,
        defaults={
            "url": metadata["youtube_url"],
            "title": metadata["title"],
            "description": metadata["description"],
            "channel_id": metadata["channel_id"],
            "channel_title": metadata["channel_title"],
            "thumbnail_url": metadata["thumbnail_url"],
            "duration_seconds": parse_youtube_duration(metadata["duration"]),
            "view_count": metadata["view_count"],
            "published_at": published_at,
            "raw_metadata": metadata,
        },
    )

    return video
