# core/permissions.py
from rest_framework import permissions

class IsAdminUser(permissions.BasePermission):
    """
    Allows access only to admin users of the organization.
    """

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'admin')


class IsMemberUser(permissions.BasePermission):
    """
    Allows access to authenticated members.
    """

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'member')


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Object-level permission to only allow owners of an object to edit it,
    or admins in the organization.
    """

    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True
        # Assume object has 'assigned_to' or 'created_by' field
        return hasattr(obj, 'assigned_to') and obj.assigned_to == request.user or \
               hasattr(obj, 'created_by') and obj.created_by == request.user
