from django.contrib.auth import authenticate, get_user_model
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Employee

User = get_user_model()
INVALID_CREDENTIALS_MSG = 'Invalid email/username or password.'


class EmployeeProfileSerializer(serializers.ModelSerializer):
    """Read-only serializer for an authenticated Employee profile."""

    class Meta:
        model = Employee
        fields = (
            'id',
            'employee_code',
            'full_name',
            'email',
            'department',
            'job_title',
            'role',
            'manager',
            'date_joined',
            'is_active',
        )
        read_only_fields = fields


class LoginSerializer(serializers.Serializer):
    """Validates username/email + password and issues JWT tokens with Employee role."""

    identifier = serializers.CharField(trim_whitespace=True)
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def _resolve_user(self, identifier):
        if '@' in identifier:
            matched_employees = list(
                Employee.objects.select_related('user')
                .filter(email__iexact=identifier)[:2]
            )
            if len(matched_employees) == 1:
                return matched_employees[0].user
            if len(matched_employees) > 1:
                return None

            matched_users = list(User.objects.filter(email__iexact=identifier)[:2])
            if len(matched_users) != 1:
                return None
            return matched_users[0]

        matched_users = list(User.objects.filter(username__iexact=identifier)[:2])
        if len(matched_users) != 1:
            return None
        return matched_users[0]

    def validate(self, attrs):
        identifier = attrs.get('identifier', '').strip()
        password = attrs.get('password', '')

        if not identifier or not password:
            raise serializers.ValidationError(INVALID_CREDENTIALS_MSG)

        user = self._resolve_user(identifier)
        if user is None or not user.is_active:
            raise serializers.ValidationError(INVALID_CREDENTIALS_MSG)

        authenticated_user = authenticate(
            request=self.context.get('request'),
            username=user.username,
            password=password,
        )
        if authenticated_user is None or not authenticated_user.is_active:
            raise serializers.ValidationError(INVALID_CREDENTIALS_MSG)

        try:
            employee = authenticated_user.employee_profile
        except Employee.DoesNotExist as exc:
            raise serializers.ValidationError(INVALID_CREDENTIALS_MSG) from exc

        if not employee.is_active:
            raise serializers.ValidationError(INVALID_CREDENTIALS_MSG)

        refresh = RefreshToken.for_user(authenticated_user)
        refresh['role'] = employee.role

        return {
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'user': {
                'id': employee.id,
                'employee_code': employee.employee_code,
                'full_name': employee.full_name,
                'email': employee.email,
                'role': employee.role,
            },
        }
