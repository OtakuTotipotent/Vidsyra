from django.shortcuts import render


def home(request):
    context = {
        "pageTitle": "Home: Explore the intelligence behind YouTube educational videos",
    }
    return render(request, "home.html", context)


def blogs():
    pass


def blog_details():
    pass


def about():
    pass
