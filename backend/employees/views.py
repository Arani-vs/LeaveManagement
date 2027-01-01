from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Employee
from .serializers import (
    ChangePasswordSerializer,
    EmployeeProfileSerializer,
    EmployeeProfileUpdateSerializer,
    LoginSerializer,
)


class LoginView(APIView):
    """Authenticates Employee, Manager, or Admin via email/username and returns JWT tokens."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data, status=status.HTTP_200_OK)


class CurrentUserView(APIView):
    """Returns or updates the authenticated user's own Employee profile."""

    permission_classes = [IsAuthenticated]

    def _get_active_employee(self, user):
        try:
            employee = user.employee_profile
        except Employee.DoesNotExist:
            return None, Response(
                {'detail': 'Employee profile not found for this account.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        if not employee.is_active:
            return None, Response(
                {'detail': 'Employee account is inactive.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        return employee, None

    def get(self, request):
        employee, error_response = self._get_active_employee(request.user)
        if error_response is not None:
            return error_response

        serializer = EmployeeProfileSerializer(employee)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request):
        employee, error_response = self._get_active_employee(request.user)
        if error_response is not None:
            return error_response

        serializer = EmployeeProfileUpdateSerializer(
            employee, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        updated_employee = serializer.save()

        return Response(
            EmployeeProfileSerializer(updated_employee).data,
            status=status.HTTP_200_OK,
        )


class ChangePasswordView(APIView):
    """Allows an authenticated user to change their own password."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data, context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {
                'detail': 'Password changed successfully. Please sign in again.',
                'relogin_required': True,
            },
            status=status.HTTP_200_OK,
        )
