from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsStudentOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return user.groups.filter(name='Student').exists()

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return getattr(obj, 'student', obj).user_id == request.user.pk
