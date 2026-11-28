from django.conf import settings
from django.utils import timezone

from articles.models import Article
from generation.models import GenerationJob
from generation.providers.ai_provider import (
    AIProviderError,
    generate_json,
)
from generation.services.prompt_builder import (
    PROMPT_VERSION,
    build_blog_prompt,
)
from videos.models import Video, VideoTranscript


class BlogGenerationError(Exception):
    pass


def _validate_article_data(data: dict) -> dict:
    required_fields = [
        "title",
        "summary",
        "introduction",
        "key_takeaways",
        "sections",
        "tags",
    ]

    for field in required_fields:
        if field not in data:
            raise BlogGenerationError(f"AI response is missing the '{field}' field.")

    if not isinstance(data["sections"], list) or not data["sections"]:
        raise BlogGenerationError("The generated article has no sections.")

    if not isinstance(data["key_takeaways"], list):
        raise BlogGenerationError("Invalid article key takeaways.")

    if not isinstance(data["tags"], list):
        raise BlogGenerationError("Invalid article tags.")

    for section in data["sections"]:
        if (
            not isinstance(section, dict)
            or not section.get("heading")
            or not section.get("content")
        ):
            raise BlogGenerationError("Invalid article section.")

    for field in ["title", "summary", "introduction"]:
        if not isinstance(data[field], str) or not data[field].strip():
            raise BlogGenerationError(f"Invalid article {field}.")

    return data


def _calculate_reading_time(data: dict) -> int:
    content = [
        data["summary"],
        data["introduction"],
        *data["key_takeaways"],
    ]

    for section in data["sections"]:
        content.append(section["heading"])
        content.append(section["content"])

    word_count = len(" ".join(content).split())

    return max(1, (word_count + 199) // 200)


def generate_blog(
    video: Video,
    transcript: VideoTranscript,
    requested_by=None,
) -> Article:
    if transcript.video_id != video.id:
        raise BlogGenerationError(
            "The transcript does not belong to the supplied video."
        )

    if transcript.language_code.lower() != "en":
        raise BlogGenerationError("Blog generation requires an English transcript.")

    job = GenerationJob.objects.create(
        requested_by=requested_by,
        source_video=video,
        job_type=GenerationJob.JobType.BLOG,
        input_url=video.url,
        status=GenerationJob.Status.PROCESSING,
        provider="openrouter",
        model_name=settings.OPENROUTER_MODEL,
        prompt_version=PROMPT_VERSION,
        input_payload={
            "transcript_id": transcript.id,
            "language_code": transcript.language_code,
        },
        started_at=timezone.now(),
    )

    try:
        system_prompt, user_prompt = build_blog_prompt(video, transcript)

        generated_data = generate_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )

        generated_data = _validate_article_data(generated_data)

        article = Article.objects.create(
            author=requested_by,
            source_video=video,
            title=generated_data["title"].strip(),
            category=str(generated_data.get("category", "")).strip(),
            summary=generated_data["summary"].strip(),
            introduction=generated_data["introduction"].strip(),
            key_takeaways=generated_data["key_takeaways"],
            sections=generated_data["sections"],
            tags=generated_data["tags"],
            reading_time_minutes=_calculate_reading_time(generated_data),
            status=Article.Status.DRAFT,
        )

        job.article = article
        job.status = GenerationJob.Status.SUCCEEDED
        job.completed_at = timezone.now()

        job.save(
            update_fields=[
                "article",
                "status",
                "completed_at",
                "updated_at",
            ]
        )

        return article

    except Exception as exc:
        job.status = GenerationJob.Status.FAILED
        job.error_message = str(exc)
        job.completed_at = timezone.now()
        job.save(
            update_fields=[
                "status",
                "error_message",
                "completed_at",
                "updated_at",
            ]
        )

        if isinstance(exc, (BlogGenerationError, AIProviderError)):
            raise BlogGenerationError(str(exc)) from exc

        raise BlogGenerationError("Blog generation failed. Please try again.") from exc
