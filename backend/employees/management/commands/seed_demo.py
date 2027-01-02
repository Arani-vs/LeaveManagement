from datetime import date, timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from employees.models import Employee
from leave_approvals.models import LeaveApproval
from leave_approvals.services import decide_leave_request
from leave_requests.models import LeaveRequest
from leave_types.models import LeaveBalance, LeaveType

User = get_user_model()

DEMO_PASSWORD = 'DemoOnly123!'

DEMO_MANAGER = {
    'username': 'apt_manager_demo',
    'email': 'apt_manager_demo@slms.local',
    'employee_code': 'MGR001',
    'full_name': 'Maya Fernando',
    'department': 'Engineering',
    'job_title': 'Engineering Manager',
    'role': Employee.Role.MANAGER,
}

DEMO_EMPLOYEE = {
    'username': 'apt_employee_demo',
    'email': 'apt_employee_demo@slms.local',
    'employee_code': 'EMP001',
    'full_name': 'Alex Perera',
    'department': 'Engineering',
    'job_title': 'Software Engineer',
    'role': Employee.Role.EMPLOYEE,
}

DEMO_LEAVE_TYPES = [
    {
        'name': 'Annual Leave',
        'description': 'Yearly paid vacation leave.',
        'default_days_per_year': 15,
        'is_paid': True,
        'requires_reason': True,
    },
    {
        'name': 'Casual Leave',
        'description': 'Short-notice personal or casual leave.',
        'default_days_per_year': 7,
        'is_paid': True,
        'requires_reason': True,
    },
    {
        'name': 'Sick Leave',
        'description': 'Medical and recovery leave.',
        'default_days_per_year': 10,
        'is_paid': True,
        'requires_reason': True,
    },
]


def _first_monday_of_year(year):
    jan_first = date(year, 1, 1)
    days_until_monday = (7 - jan_first.weekday()) % 7
    return jan_first + timedelta(days=days_until_monday)


class Command(BaseCommand):
    help = (
        'Create idempotent demo accounts (Manager and Employee), leave types, '
        'yearly balances, and sample leave requests for local development.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--update-password',
            action='store_true',
            help='Reset existing demo account passwords to the default dev password.',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Allow running even when DEBUG=False.',
        )

    def _get_or_create_employee(self, spec, joined_date, update_password, manager=None):
        user = User.objects.filter(username__iexact=spec['username']).first()
        user_created = False

        if user is None:
            if User.objects.filter(email__iexact=spec['email']).exists():
                raise CommandError(
                    f"Email {spec['email']!r} is already used by another user account."
                )
            user = User.objects.create_user(
                username=spec['username'],
                email=spec['email'],
                password=DEMO_PASSWORD,
            )
            user_created = True
        else:
            updated_fields = []
            if not user.is_active:
                user.is_active = True
                updated_fields.append('is_active')
            if update_password:
                user.set_password(DEMO_PASSWORD)
                updated_fields.append('password')
            if updated_fields:
                user.save(update_fields=updated_fields)

        employee = Employee.objects.filter(user=user).first()
        employee_created = False

        if employee is None:
            if Employee.objects.filter(employee_code=spec['employee_code']).exists():
                raise CommandError(
                    f"Employee code {spec['employee_code']!r} is already assigned."
                )
            if Employee.objects.filter(email__iexact=spec['email']).exists():
                raise CommandError(
                    f"Email {spec['email']!r} is already used by another employee profile."
                )
            employee = Employee.objects.create(
                user=user,
                employee_code=spec['employee_code'],
                full_name=spec['full_name'],
                email=spec['email'],
                department=spec['department'],
                job_title=spec['job_title'],
                role=spec['role'],
                manager=manager,
                date_joined=joined_date,
                is_active=True,
            )
            employee_created = True
        else:
            updated_emp = []
            if manager is not None and employee.manager_id is None:
                employee.manager = manager
                updated_emp.append('manager')
            if not employee.is_active:
                employee.is_active = True
                updated_emp.append('is_active')
            if updated_emp:
                employee.save(update_fields=updated_emp)

        return employee, (user_created or employee_created)

    def _seed_sample_request(
        self,
        employee,
        manager,
        leave_type,
        start_date,
        end_date,
        reason,
        target_status,
        comment='',
    ):
        existing = LeaveRequest.objects.filter(
            employee=employee,
            leave_type=leave_type,
            start_date=start_date,
            end_date=end_date,
        ).first()
        if existing is not None:
            return False

        leave_request = LeaveRequest(
            employee=employee,
            leave_type=leave_type,
            start_date=start_date,
            end_date=end_date,
            reason=reason,
            status=LeaveRequest.Status.PENDING,
        )
        leave_request.full_clean()
        leave_request.save()

        if target_status == LeaveRequest.Status.APPROVED:
            decide_leave_request(
                leave_request_id=leave_request.id,
                approver=manager,
                decision=LeaveApproval.Decision.APPROVED,
                comment=comment,
            )
        elif target_status == LeaveRequest.Status.REJECTED:
            decide_leave_request(
                leave_request_id=leave_request.id,
                approver=manager,
                decision=LeaveApproval.Decision.REJECTED,
                comment=comment,
            )

        return True

    def handle(self, *args, **options):
        if not settings.DEBUG and not options['force']:
            raise CommandError(
                'Refusing to seed demo accounts when DEBUG=False. '
                'Pass --force only if you intend to seed demo data here.'
            )

        update_password = options['update_password']
        current_year = timezone.localdate().year
        joined_date = date(current_year - 1, 1, 15)

        with transaction.atomic():
            manager, mgr_created = self._get_or_create_employee(
                DEMO_MANAGER,
                joined_date=joined_date,
                update_password=update_password,
            )
            employee, emp_created = self._get_or_create_employee(
                DEMO_EMPLOYEE,
                joined_date=joined_date,
                update_password=update_password,
                manager=manager,
            )

            leave_types = {}
            lt_created_count = 0
            for spec in DEMO_LEAVE_TYPES:
                lt, created = LeaveType.objects.get_or_create(
                    name=spec['name'],
                    defaults={
                        'description': spec['description'],
                        'default_days_per_year': spec['default_days_per_year'],
                        'is_paid': spec['is_paid'],
                        'requires_reason': spec['requires_reason'],
                        'is_active': True,
                    },
                )
                leave_types[spec['name']] = lt
                if created:
                    lt_created_count += 1

            bal_created_count = 0
            for emp in (manager, employee):
                for lt in leave_types.values():
                    _, created = LeaveBalance.objects.get_or_create(
                        employee=emp,
                        leave_type=lt,
                        year=current_year,
                        defaults={
                            'allocated_days': lt.default_days_per_year,
                            'used_days': 0,
                        },
                    )
                    if created:
                        bal_created_count += 1

            first_mon = _first_monday_of_year(current_year)
            sample_specs = [
                (
                    leave_types['Casual Leave'],
                    first_mon,
                    first_mon + timedelta(days=1),
                    'Family errands and appointments.',
                    LeaveRequest.Status.APPROVED,
                    'Approved for personal time off.',
                ),
                (
                    leave_types['Sick Leave'],
                    first_mon + timedelta(days=7),
                    first_mon + timedelta(days=7),
                    'Routine dental follow-up.',
                    LeaveRequest.Status.REJECTED,
                    'Release day conflict — please reschedule if possible.',
                ),
                (
                    leave_types['Annual Leave'],
                    first_mon + timedelta(days=14),
                    first_mon + timedelta(days=16),
                    'Planned mid-month family trip.',
                    LeaveRequest.Status.PENDING,
                    '',
                ),
            ]

            req_created_count = 0
            for lt, start, end, reason, target_status, comment in sample_specs:
                created = self._seed_sample_request(
                    employee=employee,
                    manager=manager,
                    leave_type=lt,
                    start_date=start,
                    end_date=end,
                    reason=reason,
                    target_status=target_status,
                    comment=comment,
                )
                if created:
                    req_created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Demo seed complete for {current_year}: '
                f'manager={"created" if mgr_created else "exists"}, '
                f'employee={"created" if emp_created else "exists"}, '
                f'leave_types_created={lt_created_count}, '
                f'balances_created={bal_created_count}, '
                f'requests_created={req_created_count}.'
            )
        )
        self.stdout.write(
            f"Demo Employee login: username={DEMO_EMPLOYEE['username']} / password={DEMO_PASSWORD}"
        )
        self.stdout.write(
            f"Demo Manager login:  username={DEMO_MANAGER['username']} / password={DEMO_PASSWORD}"
        )
