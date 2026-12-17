from django.http import HttpResponse
from django.template.loader import render_to_string

ERROR_PAGES = {
    400: {
        "title": "Bad request",
        "message": "The request could not be understood. Please check the link and try again.",
        "image": "images/errors/400.svg",
    },
    403: {
        "title": "Access denied",
        "message": "You don't have permission to view this page.",
        "image": "images/errors/403.svg",
    },
    404: {
        "title": "Page not found",
        "message": "The page you're looking for doesn't exist or has been moved.",
        "image": "images/errors/404.svg",
    },
    500: {
        "title": "Something went wrong",
        "message": "We're having trouble on our side. Please try again in a moment.",
        "image": "images/errors/500.svg",
    },
}


def render_error(request, status=500, message=None, title=None, image=None):
    info = ERROR_PAGES.get(status, ERROR_PAGES[500])
    html = render_to_string("error.html", {
        "status": status,
        "title": title or info["title"],
        "message": message or info["message"],
        "image": image or info["image"],
    })
    response = HttpResponse(html, status=status, content_type="text/html")
    response._error_page = True
    return response


def handler400(request, exception=None):
    return render_error(request, 400)


def handler403(request, exception=None):
    return render_error(request, 403)


def handler404(request, exception=None):
    return render_error(request, 404)


def handler500(request):
    return render_error(request, 500)

class AppError(Exception):
    def __init__(self, status=500, message=None, title=None, image=None):
        self.status = status
        self.message = message
        self.title = title
        self.image = image
        super().__init__(message or "")