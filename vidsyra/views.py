"""Page views for the Vidsyra application."""

from django.shortcuts import render

from .utils.youtube import extract_youtube_video_id


def home(request):
    """Render the homepage and perform safe URL-shape validation on submit."""
    context = {
        "page_title": "Explore the intelligence behind YouTube videos",
        "page_description": "Turn YouTube videos into a clearer learning experience with Vidsyra.",
        "submitted_url": "",
        "youtube_video_id": None,
        "link_validated": False,
    }

    if request.method == "POST":
        # Keep the primary field name stable while accepting common aliases for
        # progressive enhancement and older forms during the UI refactor.
        submitted_url = (
            request.POST.get("link")
            or request.POST.get("youtube_url")
            or request.POST.get("video_url")
            or request.POST.get("url")
            or ""
        ).strip()
        context["submitted_url"] = submitted_url

        if not submitted_url:
            context["error"] = "Paste a YouTube video URL to continue."
        else:
            try:
                video_id = extract_youtube_video_id(submitted_url)
            except ValueError as exc:
                context["error"] = str(exc)
            else:
                context["youtube_video_id"] = video_id
                context["link_validated"] = True

    return render(request, "home.html", context)


def articles(request):
    """Render the current editorial/article collection prototype."""
    context = {
        "page_title": "Explore Articles and Insights",
        "search_query": request.GET.get("q", "").strip(),
    }
    return render(request, "pages/articles.html", context)


def article_details(request, slug=None):
    """Render the current article-details prototype.

    The optional slug route is ready for database-backed articles in a later
    phase. Until then, the page uses the existing editorial example content.
    """
    context = {
        "page_title": "Understanding Artificial Intelligence",
        "article_slug": slug,
    }
    return render(request, "pages/article-details.html", context)


def about(request):
    """Render the Vidsyra information and contact page."""
    return render(
        request,
        "pages/about.html",
        {"page_title": "About Vidsyra"},
    )


def login(request):
    """Render the login design; authentication is implemented in a later phase."""
    return render(
        request,
        "auth/login.html",
        {"page_title": "Log in to Vidsyra", "authentication_available": False},
    )


def signup(request):
    """Render the signup design; authentication is implemented in a later phase."""
    return render(
        request,
        "auth/signup.html",
        {
            "page_title": "Create your Vidsyra account",
            "authentication_available": False,
        },
    )
