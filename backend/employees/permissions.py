from rest_framework.permissions import BasePermission

from .models import Employee


class _HasEmployeeRole(BasePermission):
    """Base permission verifying an active User, active Employee profile, and database role."""

    allowed_roles = ()

    def has_permission(self, request, view):
        user = getattr(request, 'user', None)
        if not user or not user.is_authenticated or not user.is_active:
            return False

        try:
            employee = user.employee_profile
        except Employee.DoesNotExist:
            return False

        if not employee.is_active:
            return False

        return employee.role in self.allowed_roles


class IsEmployee(_HasEmployeeRole):
    """Allows access only to authenticated active users with EMPLOYEE role."""

    allowed_roles = (Employee.Role.EMPLOYEE,)


class IsManager(_HasEmployeeRole):
    """Allows access only to authenticated active users with MANAGER role."""

    allowed_roles = (Employee.Role.MANAGER,)


class IsAdmin(_HasEmployeeRole):
    """Allows access only to authenticated active users with ADMIN role."""

    allowed_roles = (Employee.Role.ADMIN,)


class IsManagerOrAdmin(_HasEmployeeRole):
    """Allows access only to authenticated active users with MANAGER or ADMIN role."""

    allowed_roles = (Employee.Role.MANAGER, Employee.Role.ADMIN)
