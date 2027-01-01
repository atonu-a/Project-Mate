import logging

from django.conf import settings
from django.core.exceptions import PermissionDenied, SuspiciousOperation
from django.http import Http404

from .errors import AppError, render_error

logger = logging.getLogger(__name__)


def _wants_json(request):
    return (
        request.headers.get("x-requested-with") == "XMLHttpRequest"
        or "application/json" in request.headers.get("accept", "")
    )


class ErrorPageMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if settings.DEBUG:
            return response

        if (
            response.status_code >= 400
            and not getattr(response, "_error_page", False)
            and not _wants_json(request)
            and response.get("Content-Type", "").startswith("text/html")
        ):
            return render_error(request, response.status_code)

        return response

    def process_exception(self, request, exception):
        if settings.DEBUG:
            return None

        if _wants_json(request):
            return None

        if isinstance(exception, AppError):
            return render_error(
                request,
                exception.status,
                message=exception.message,
                title=exception.title,
                image=exception.image,
            )

        if isinstance(exception, Http404):
            return render_error(request, 404)

        if isinstance(exception, PermissionDenied):
            return render_error(request, 403)

        if isinstance(exception, SuspiciousOperation):
            return render_error(request, 400)

        logger.exception("Unhandled error on %s", request.path)
        return render_error(request, 500)