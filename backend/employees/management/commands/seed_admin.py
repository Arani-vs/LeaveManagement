import os

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_email
from django.db import transaction
from django.utils import timezone

from employees.models import Employee

User = get_user_model()

DEFAULT_ADMIN_EMPLOYEE_CODE = 'ADMIN001'
DEFAULT_ADMIN_FULL_NAME = 'System Admin'
DEFAULT_ADMIN_DEPARTMENT = 'Administration'

PLACEHOLDER_USERNAMES = {'your-admin-username'}
PLACEHOLDER_PASSWORDS = {'replace-with-a-strong-password'}


class Command(BaseCommand):
    help = (
        'Create or update the local Admin account and linked Employee profile '
        'from ADMIN_USERNAME, ADMIN_EMAIL, and ADMIN_PASSWORD environment variables.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--update-password',
            action='store_true',
            help='Reset the existing admin user password to ADMIN_PASSWORD from the environment.',
        )

    def _get_credentials(self):
        username = (os.getenv('ADMIN_USERNAME') or '').strip()
        email = (os.getenv('ADMIN_EMAIL') or '').strip()
        password = os.getenv('ADMIN_PASSWORD') or ''

        missing = []
        if not username:
            missing.append('ADMIN_USERNAME')
        if not email:
            missing.append('ADMIN_EMAIL')
        if not password.strip():
            missing.append('ADMIN_PASSWORD')

        if missing:
            raise CommandError(
                f"Missing required environment variable(s): {', '.join(missing)}. "
                'Set them in backend/.env before running seed_admin.'
            )

        if username in PLACEHOLDER_USERNAMES or password in PLACEHOLDER_PASSWORDS:
            raise CommandError(
                'Placeholder admin credentials detected. '
                'Update ADMIN_USERNAME and ADMIN_PASSWORD in backend/.env before running seed_admin.'
            )

        try:
            validate_email(email)
        except ValidationError as exc:
            raise CommandError(f'ADMIN_EMAIL is not a valid email address: {email}') from exc

        return username, email, password

    def handle(self, *args, **options):
        update_password = options['update_password']
        username, email, password = self._get_credentials()

        with transaction.atomic():
            matching_users = list(User.objects.filter(username__iexact=username)[:2])
            if len(matching_users) > 1:
                raise CommandError(
                    f'Multiple user accounts match ADMIN_USERNAME={username!r}.'
                )

            existing_user = matching_users[0] if matching_users else None
            user_created = False
            password_updated = False

            if existing_user is None:
                if User.objects.filter(email__iexact=email).exists():
                    raise CommandError(
                        f'ADMIN_EMAIL={email!r} is already used by another user account.'
                    )
                if Employee.objects.filter(email__iexact=email).exists():
                    raise CommandError(
                        f'ADMIN_EMAIL={email!r} is already used by another employee profile.'
                    )
                user = User.objects.create_superuser(
                    username=username,
                    email=email,
                    password=password,
                )
                user_created = True
            else:
                if User.objects.filter(email__iexact=email).exclude(pk=existing_user.pk).exists():
                    raise CommandError(
                        f'ADMIN_EMAIL={email!r} is already used by another user account.'
                    )

                user = existing_user
                updated_fields = []
                if user.email.lower() != email.lower():
                    user.email = email
                    updated_fields.append('email')
                if not user.is_staff:
                    user.is_staff = True
                    updated_fields.append('is_staff')
                if not user.is_superuser:
                    user.is_superuser = True
                    updated_fields.append('is_superuser')
                if not user.is_active:
                    user.is_active = True
                    updated_fields.append('is_active')

                if update_password:
                    user.set_password(password)
                    updated_fields.append('password')
                    password_updated = True

                if updated_fields:
                    user.save(update_fields=updated_fields)

            employee = Employee.objects.filter(user=user).first()
            employee_created = False

            if employee is None:
                if Employee.objects.filter(email__iexact=email).exists():
                    raise CommandError(
                        f'ADMIN_EMAIL={email!r} is already used by another employee profile.'
                    )
                if Employee.objects.filter(employee_code=DEFAULT_ADMIN_EMPLOYEE_CODE).exists():
                    raise CommandError(
                        f'Employee code {DEFAULT_ADMIN_EMPLOYEE_CODE!r} is already assigned to another employee.'
                    )
                employee = Employee.objects.create(
                    user=user,
                    employee_code=DEFAULT_ADMIN_EMPLOYEE_CODE,
                    full_name=DEFAULT_ADMIN_FULL_NAME,
                    email=email,
                    department=DEFAULT_ADMIN_DEPARTMENT,
                    job_title='',
                    role=Employee.Role.ADMIN,
                    date_joined=timezone.localdate(),
                    is_active=True,
                )
                employee_created = True
            else:
                if Employee.objects.filter(email__iexact=email).exclude(pk=employee.pk).exists():
                    raise CommandError(
                        f'ADMIN_EMAIL={email!r} is already used by another employee profile.'
                    )
                updated_emp_fields = []
                if employee.email.lower() != email.lower():
                    employee.email = email
                    updated_emp_fields.append('email')
                if employee.role != Employee.Role.ADMIN:
                    employee.role = Employee.Role.ADMIN
                    updated_emp_fields.append('role')
                if not employee.is_active:
                    employee.is_active = True
                    updated_emp_fields.append('is_active')
                if updated_emp_fields:
                    employee.save(update_fields=updated_emp_fields)

        if user_created and employee_created:
            self.stdout.write(
                self.style.SUCCESS(
                    f'Created admin account "{user.username}" ({employee.employee_code}).'
                )
            )
        elif password_updated:
            self.stdout.write(
                self.style.SUCCESS(
                    f'Admin account "{user.username}" verified and password updated.'
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f'Admin account "{user.username}" already exists and is active '
                    '(password unchanged; pass --update-password to reset).'
                )
            )
