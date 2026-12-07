from django.contrib import admin

from .models import (
    Article,
    ArticleSection,
    Bookmark,
    ProcessingJob,
    Video,
    VideoAnalysis,
    VideoRecommendation,
)


class ArticleSectionInline(admin.TabularInline):
    model = ArticleSection
    extra = 0
    ordering = ("position",)


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = (
        "youtube_id",
        "title",
        "channel_title",
        "visibility",
        "created_at",
    )
    list_filter = ("visibility", "created_at")
    search_fields = ("youtube_id", "title", "channel_title")
    readonly_fields = ("created_at", "updated_at", "metadata_fetched_at")


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "source_video",
        "status",
        "visibility",
        "published_at",
    )
    list_filter = ("status", "visibility", "created_at")
    search_fields = ("title", "slug", "source_video__youtube_id")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ArticleSectionInline]
    readonly_fields = ("created_at", "updated_at")


@admin.register(VideoAnalysis)
class VideoAnalysisAdmin(admin.ModelAdmin):
    list_display = (
        "video",
        "version",
        "status",
        "transcript_available",
        "analyzed_at",
    )
    list_filter = ("status", "transcript_source")
    search_fields = ("video__youtube_id", "video__title")
    readonly_fields = ("created_at", "updated_at")


@admin.register(ProcessingJob)
class ProcessingJobAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "job_type",
        "video",
        "status",
        "progress",
        "created_at",
    )
    list_filter = ("job_type", "status", "created_at")
    search_fields = ("video__youtube_id", "error_message")
    readonly_fields = ("created_at", "updated_at")


@admin.register(Bookmark)
class BookmarkAdmin(admin.ModelAdmin):
    list_display = ("user", "article", "created_at")
    search_fields = ("user__username", "article__title")
    readonly_fields = ("created_at", "updated_at")


@admin.register(VideoRecommendation)
class VideoRecommendationAdmin(admin.ModelAdmin):
    list_display = (
        "source_video",
        "recommended_video",
        "rank",
        "recommendation_source",
    )
    search_fields = (
        "source_video__youtube_id",
        "recommended_video__youtube_id",
    )
    list_filter = ("recommendation_source",)
    readonly_fields = ("created_at", "updated_at")
