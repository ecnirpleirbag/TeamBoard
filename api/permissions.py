from rest_framework.permissions import BasePermission

from .models import Company


class IsAdminUser(BasePermission):
    """Allow access only to authenticated users whose Company role is ADMIN."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and hasattr(request.user, 'company')
            and request.user.company.role == Company.Role.ADMIN
        )
