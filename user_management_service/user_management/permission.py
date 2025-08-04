from rest_framework.permissions import BasePermission
from django.conf import settings

class HasInternalServiceToken(BasePermission):
    def has_permission(self, request, view):
        expected_token = getattr(settings, "INTERNAL_SERVICE_TOKEN", None)
        provided_token = request.headers.get("X-Internal-Token")
        return expected_token and provided_token == expected_token
