from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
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


class EmployeeProfileUpdateSerializer(serializers.ModelSerializer):
    """Allows updating only full_name and email for the authenticated Employee."""

    class Meta:
        model = Employee
        fields = ('full_name', 'email')

    def validate_full_name(self, value):
        trimmed = value.strip()
        if not trimmed:
            raise serializers.ValidationError('Full name cannot be empty.')
        return trimmed

    def validate_email(self, value):
        trimmed = value.strip().lower()
        if not trimmed:
            raise serializers.ValidationError('Email address cannot be empty.')

        qs = Employee.objects.filter(email__iexact=trimmed)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                'An employee with this email address already exists.'
            )
        return trimmed

    def update(self, instance, validated_data):
        with transaction.atomic():
            new_email = validated_data.get('email')
            if 'full_name' in validated_data:
                instance.full_name = validated_data['full_name']
            if new_email is not None and new_email.lower() != instance.email.lower():
                instance.email = new_email
                user = instance.user
                user.email = new_email
                user.save(update_fields=['email'])
            instance.save(update_fields=['full_name', 'email', 'updated_at'])
        return instance


class ChangePasswordSerializer(serializers.Serializer):
    """Validates and updates the authenticated user's password."""

    current_password = serializers.CharField(write_only=True, trim_whitespace=False)
    new_password = serializers.CharField(write_only=True, trim_whitespace=False)
    confirm_password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate_current_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError('Current password is incorrect.')
        return value

    def validate(self, attrs):
        user = self.context['request'].user
        current_password = attrs.get('current_password', '')
        new_password = attrs.get('new_password', '')
        confirm_password = attrs.get('confirm_password', '')

        if new_password != confirm_password:
            raise serializers.ValidationError(
                {'confirm_password': 'New password and confirmation do not match.'}
            )

        if new_password == current_password:
            raise serializers.ValidationError(
                {'new_password': 'New password must be different from your current password.'}
            )

        validate_password(new_password, user=user)
        return attrs

    def save(self, **kwargs):
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save(update_fields=['password'])
        return user
