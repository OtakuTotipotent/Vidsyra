from django.shortcuts import render

from videos.services.transcript import TranscriptError, fetch_and_save_transcript
from videos.services.video import fetch_and_save_video
from videos.services.youtube import YouTubeError


def home(request):
    context = {
        "pageTitle": "Home of Intelligence Behind Videos",
    }

    if request.method == "POST":
        url = request.POST.get("link", "").strip()
        context["submitted_url"] = url

        try:
            video = fetch_and_save_video(url)
            context["video"] = video

            try:
                context["transcript"] = fetch_and_save_transcript(video)

            except TranscriptError as exc:
                context["transcript_error"] = str(exc)

        except YouTubeError as exc:
            context["error"] = str(exc)

    return render(request, "home.html", context)
