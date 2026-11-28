from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from generation.services.blog_generator import (
    BlogGenerationError,
    generate_blog,
)
from videos.models import Video, VideoTranscript


@require_POST
def generate_blog_view(request, video_id):
    video = get_object_or_404(Video, pk=video_id)

    transcript = VideoTranscript.objects.filter(
        video=video,
        language_code="en",
    ).first()

    context = {
        "pageTitle": "Generate Your Blog",
        "video": video,
        "submitted_url": video.url,
        "transcript": transcript,
    }

    if not transcript:
        context["generation_error"] = (
            "An English transcript is required before generating a blog."
        )
        return render(request, "home.html", context)

    try:
        context["generated_article"] = generate_blog(
            video=video,
            transcript=transcript,
            requested_by=(request.user if request.user.is_authenticated else None),
        )

    except BlogGenerationError as exc:
        context["generation_error"] = str(exc)

    return render(request, "home.html", context)
