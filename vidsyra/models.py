"""Database models for Vidsyra.

The application uses separate MongoDB collections for videos, articles,
analysis records, processing jobs, recommendations, and bookmarks.
"""

from django.conf import settings
from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
    RegexValidator,
)
from django.db import models
from django.utils import timezone

youtube_id_validator = RegexValidator(
    regex=r"^[A-Za-z0-9_-]{11}$",
    message="A YouTube video ID must contain exactly 11 valid characters.",
)


class TimestampedModel(models.Model):
    """Abstract base model providing creation and update timestamps."""

    created_at = models.DateTimeField(default=timezone.now, editable=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Video(TimestampedModel):
    """A YouTube video submitted to or discovered by Vidsyra."""

    class Visibility(models.TextChoices):
        PUBLIC = "public", "Public"
        UNLISTED = "unlisted", "Unlisted"
        PRIVATE = "private", "Private"
        UNKNOWN = "unknown", "Unknown"

    youtube_id = models.CharField(
        max_length=11,
        unique=True,
        validators=[youtube_id_validator],
    )
    url = models.URLField(max_length=2048)
    title = models.CharField(max_length=500, blank=True)
    description = models.TextField(blank=True)

    channel_id = models.CharField(max_length=100, blank=True)
    channel_title = models.CharField(max_length=255, blank=True)

    thumbnail_url = models.URLField(max_length=2048, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)

    duration_seconds = models.PositiveIntegerField(null=True, blank=True)
    view_count = models.PositiveBigIntegerField(null=True, blank=True)
    like_count = models.PositiveBigIntegerField(null=True, blank=True)
    comment_count = models.PositiveBigIntegerField(null=True, blank=True)

    visibility = models.CharField(
        max_length=20,
        choices=Visibility.choices,
        default=Visibility.UNKNOWN,
    )

    # Flexible source metadata returned by the YouTube API.
    metadata = models.JSONField(default=dict, blank=True)

    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="submitted_videos",
        null=True,
        blank=True,
    )

    metadata_fetched_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["youtube_id"], name="video_youtube_id_idx"),
            models.Index(fields=["channel_id"], name="video_channel_id_idx"),
            models.Index(fields=["-created_at"], name="video_created_idx"),
        ]

    def __str__(self):
        return self.title or self.youtube_id

    @property
    def embed_url(self):
        return f"https://www.youtube-nocookie.com/embed/{self.youtube_id}"

    @property
    def watch_url(self):
        return f"https://www.youtube.com/watch?v={self.youtube_id}"


class Article(TimestampedModel):
    """An educational article generated from a source video."""

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        ARCHIVED = "archived", "Archived"

    class Visibility(models.TextChoices):
        PRIVATE = "private", "Private"
        UNLISTED = "unlisted", "Unlisted"
        PUBLIC = "public", "Public"

    source_video = models.ForeignKey(
        Video,
        on_delete=models.PROTECT,
        related_name="articles",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="created_articles",
        null=True,
        blank=True,
    )

    title = models.CharField(max_length=300)
    slug = models.SlugField(max_length=350, unique=True)
    subtitle = models.CharField(max_length=500, blank=True)
    excerpt = models.TextField(blank=True)
    summary = models.TextField(blank=True)

    # Flexible arrays of strings, stored as BSON arrays.
    key_takeaways = models.JSONField(default=list, blank=True)
    tags = models.JSONField(default=list, blank=True)

    reading_time_minutes = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(600)],
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    visibility = models.CharField(
        max_length=20,
        choices=Visibility.choices,
        default=Visibility.PRIVATE,
    )

    ai_provider = models.CharField(max_length=100, blank=True)
    ai_model = models.CharField(max_length=150, blank=True)

    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-published_at", "-created_at"]
        indexes = [
            models.Index(
                fields=["status", "visibility"],
                name="article_status_visibility_idx",
            ),
            models.Index(
                fields=["-published_at"],
                name="article_published_idx",
            ),
            models.Index(
                fields=["source_video"],
                name="article_source_video_idx",
            ),
        ]

    def __str__(self):
        return self.title

    def publish(self):
        """Mark the article as published and set its publication time."""
        self.status = self.Status.PUBLISHED
        self.visibility = self.Visibility.PUBLIC
        self.published_at = timezone.now()
        self.save(
            update_fields=[
                "status",
                "visibility",
                "published_at",
                "updated_at",
            ]
        )


class ArticleSection(TimestampedModel):
    """An ordered section belonging to an educational article."""

    class SectionType(models.TextChoices):
        INTRODUCTION = "introduction", "Introduction"
        CONTENT = "content", "Content"
        EXAMPLE = "example", "Example"
        CONCLUSION = "conclusion", "Conclusion"
        REFERENCES = "references", "References"

    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name="sections",
    )

    heading = models.CharField(max_length=300)
    anchor_id = models.SlugField(max_length=320, blank=True)
    content = models.TextField()

    section_type = models.CharField(
        max_length=20,
        choices=SectionType.choices,
        default=SectionType.CONTENT,
    )

    position = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1)],
    )

    class Meta:
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(
                fields=["article", "position"],
                name="uniq_article_section_pos",
            ),
        ]
        indexes = [
            models.Index(
                fields=["article", "position"],
                name="section_article_order_idx",
            ),
        ]

    def __str__(self):
        return f"{self.article.title} — {self.heading}"


class VideoAnalysis(TimestampedModel):
    """Transcript and AI analysis data associated with a video."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"
        UNAVAILABLE = "unavailable", "Unavailable"

    class TranscriptSource(models.TextChoices):
        YOUTUBE = "youtube", "YouTube captions"
        USER = "user", "User provided"
        OTHER = "other", "Other source"
        NONE = "none", "Not available"

    video = models.ForeignKey(
        Video,
        on_delete=models.CASCADE,
        related_name="analyses",
    )

    version = models.PositiveSmallIntegerField(default=1)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    transcript_source = models.CharField(
        max_length=20,
        choices=TranscriptSource.choices,
        default=TranscriptSource.NONE,
    )
    transcript_language = models.CharField(max_length=20, blank=True)
    transcript = models.TextField(blank=True)
    transcript_available = models.BooleanField(default=False)

    summary = models.TextField(blank=True)
    topics = models.JSONField(default=list, blank=True)
    analysis_data = models.JSONField(default=dict, blank=True)

    analyzed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["video", "version"],
                name="uniq_video_analysis_version",
            ),
        ]
        indexes = [
            models.Index(
                fields=["video", "status"],
                name="analysis_video_status_idx",
            ),
        ]

    def __str__(self):
        return f"Analysis {self.version} — {self.video.youtube_id}"


class ProcessingJob(TimestampedModel):
    """Tracks asynchronous processing and AI-generation operations."""

    class JobType(models.TextChoices):
        VIDEO_METADATA = "video_metadata", "Video metadata"
        TRANSCRIPT = "transcript", "Transcript retrieval"
        ANALYSIS = "analysis", "Video analysis"
        ARTICLE_GENERATION = "article_generation", "Article generation"
        RECOMMENDATIONS = "recommendations", "Recommendations"

    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"
        CANCELLED = "cancelled", "Cancelled"

    video = models.ForeignKey(
        Video,
        on_delete=models.CASCADE,
        related_name="processing_jobs",
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="vidsyra_jobs",
        null=True,
        blank=True,
    )
    article = models.ForeignKey(
        Article,
        on_delete=models.SET_NULL,
        related_name="processing_jobs",
        null=True,
        blank=True,
    )

    job_type = models.CharField(max_length=30, choices=JobType.choices)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.QUEUED,
    )

    progress = models.PositiveSmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    attempt_count = models.PositiveSmallIntegerField(default=0)

    input_data = models.JSONField(default=dict, blank=True)
    result_data = models.JSONField(default=dict, blank=True)

    error_code = models.CharField(max_length=100, blank=True)
    error_message = models.TextField(blank=True)

    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["status", "created_at"],
                name="job_status_created_idx",
            ),
            models.Index(
                fields=["video", "job_type"],
                name="job_video_type_idx",
            ),
        ]

    def __str__(self):
        return f"{self.get_job_type_display()} — {self.status}"


class Bookmark(TimestampedModel):
    """An article saved by a registered user."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="vidsyra_bookmarks",
    )
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name="bookmarks",
    )

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "article"],
                name="uniq_user_article_bookmark",
            ),
        ]
        indexes = [
            models.Index(
                fields=["user", "-created_at"],
                name="bookmark_user_created_idx",
            ),
        ]

    def __str__(self):
        return f"{self.user} — {self.article.title}"


class VideoRecommendation(TimestampedModel):
    """A related video recommended for another source video."""

    source_video = models.ForeignKey(
        Video,
        on_delete=models.CASCADE,
        related_name="recommendations",
    )
    recommended_video = models.ForeignKey(
        Video,
        on_delete=models.CASCADE,
        related_name="recommended_by",
    )

    rank = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
    )
    reason = models.TextField(blank=True)
    recommendation_source = models.CharField(
        max_length=100,
        blank=True,
        help_text="For example: YouTube API or AI-generated.",
    )

    class Meta:
        ordering = ["rank"]
        constraints = [
            models.UniqueConstraint(
                fields=["source_video", "recommended_video"],
                name="uniq_video_reco_pair",
            ),
        ]
        indexes = [
            models.Index(
                fields=["source_video", "rank"],
                name="recommendation_rank_idx",
            ),
        ]

    def __str__(self):
        return f"{self.source_video.youtube_id} → {self.recommended_video.youtube_id}"
