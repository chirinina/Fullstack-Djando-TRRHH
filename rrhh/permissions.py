from rest_framework import permissions

class IsAdminRole(permissions.BasePermission):
    """
    Allows access only to users in the 'Administrador' group.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.groups.filter(name='Administrador').exists() or request.user.is_superuser


class IsTrabajadorRole(permissions.BasePermission):
    """
    Allows access only to users in the 'Trabajador' group.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.groups.filter(name='Trabajador').exists()


class IsVisualizadorRole(permissions.BasePermission):
    """
    Allows API read-only access to users in the 'Visualizador' group.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.groups.filter(name='Visualizador').exists() and request.method in permissions.SAFE_METHODS:
            return True
        return False


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow administrators to edit it.
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.user and request.user.is_authenticated:
            return request.user.groups.filter(name='Administrador').exists() or request.user.is_superuser
        return False
