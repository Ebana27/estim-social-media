from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsTeacherOrAdmin(BasePermission):
    """Lecture ouverte aux utilisateurs connectés, écriture réservée
    aux enseignants et à l'administration."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return request.user.is_authenticated
        return bool(
            request.user.is_authenticated
            and request.user.role in ("teacher", "admin")
        )
