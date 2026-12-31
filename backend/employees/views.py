from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Employee
from .serializers import EmployeeProfileSerializer, LoginSerializer


class LoginView(APIView):
    """Authenticates Employee, Manager, or Admin via email/username and returns JWT tokens."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data, status=status.HTTP_200_OK)


class CurrentUserView(APIView):
    """Returns the authenticated user's Employee profile."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            employee = request.user.employee_profile
        except Employee.DoesNotExist:
            return Response(
                {'detail': 'Employee profile not found for this account.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        if not employee.is_active:
            return Response(
                {'detail': 'Employee account is inactive.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = EmployeeProfileSerializer(employee)
        return Response(serializer.data, status=status.HTTP_200_OK)
