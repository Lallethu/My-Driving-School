from django.shortcuts import render


def home(request):
    return render(request, "home.html")


def about(request):
    return render(request, "about.html")


def handler404(request, exception=None):
    return render(request, "404.html", status=404, context={"exception": exception})
