from django.contrib.auth import logout


class AdminSessionGuardMiddleware:
    """Log out non-staff users before they reach the Django admin."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if (
            request.path.startswith("/admin/")
            and request.user.is_authenticated
            and not request.user.is_staff
        ):
            logout(request)

        return self.get_response(request)
