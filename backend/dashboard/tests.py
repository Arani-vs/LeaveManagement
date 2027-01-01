from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from employees.models import Employee
from leave_requests.models import LeaveRequest
from leave_types.models import LeaveBalance, LeaveType


class EmployeeDashboardAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.dashboard_url = reverse('employee-dashboard')
        self.current_year = timezone.localdate().year
        self.test_password = 'TestPass!2026'

        self.mgr_user = User.objects.create_user(
            username='dash_mgr',
            password=self.test_password,
        )
        self.manager = Employee.objects.create(
            user=self.mgr_user,
            employee_code='DMGR01',
            full_name='Dashboard Manager',
            email='dash_mgr@example.com',
            department='Engineering',
            role=Employee.Role.MANAGER,
            date_joined=date(2024, 1, 1),
        )

        self.adm_user = User.objects.create_user(
            username='dash_adm',
            password=self.test_password,
        )
        self.admin = Employee.objects.create(
            user=self.adm_user,
            employee_code='DADM01',
            full_name='Dashboard Admin',
            email='dash_adm@example.com',
            department='HR',
            role=Employee.Role.ADMIN,
            date_joined=date(2023, 1, 1),
        )

        self.emp1_user = User.objects.create_user(
            username='dash_emp1',
            password=self.test_password,
        )
        self.emp1 = Employee.objects.create(
            user=self.emp1_user,
            employee_code='DEMP01',
            full_name='Employee One',
            email='dash_emp1@example.com',
            department='Engineering',
            job_title='Developer',
            role=Employee.Role.EMPLOYEE,
            manager=self.manager,
            date_joined=date(2025, 2, 1),
        )

        self.emp2_user = User.objects.create_user(
            username='dash_emp2',
            password=self.test_password,
        )
        self.emp2 = Employee.objects.create(
            user=self.emp2_user,
            employee_code='DEMP02',
            full_name='Employee Two',
            email='dash_emp2@example.com',
            department='Design',
            role=Employee.Role.EMPLOYEE,
            manager=self.manager,
            date_joined=date(2025, 3, 1),
        )

        self.annual = LeaveType.objects.create(
            name='Annual',
            default_days_per_year=14,
            is_paid=True,
            requires_reason=True,
        )
        self.casual = LeaveType.objects.create(
            name='Casual',
            default_days_per_year=7,
            is_paid=True,
            requires_reason=True,
        )

        # Current year balances for emp1
        LeaveBalance.objects.create(
            employee=self.emp1,
            leave_type=self.annual,
            year=self.current_year,
            allocated_days=14,
            used_days=4,
        )
        LeaveBalance.objects.create(
            employee=self.emp1,
            leave_type=self.casual,
            year=self.current_year,
            allocated_days=7,
            used_days=2,
        )

        # Previous year balance for emp1
        LeaveBalance.objects.create(
            employee=self.emp1,
            leave_type=self.annual,
            year=self.current_year - 1,
            allocated_days=10,
            used_days=5,
        )

        # Balance for emp2 (must never appear in emp1 dashboard)
        LeaveBalance.objects.create(
            employee=self.emp2,
            leave_type=self.annual,
            year=self.current_year,
            allocated_days=20,
            used_days=1,
        )

        # Create 6 leave requests for emp1 across all statuses
        statuses = [
            LeaveRequest.Status.PENDING,
            LeaveRequest.Status.PENDING,
            LeaveRequest.Status.APPROVED,
            LeaveRequest.Status.REJECTED,
            LeaveRequest.Status.CANCELLED,
            LeaveRequest.Status.APPROVED,
        ]
        for idx, req_status in enumerate(statuses, start=1):
            LeaveRequest.objects.create(
                employee=self.emp1,
                leave_type=self.annual,
                start_date=date(self.current_year, idx, 1),
                end_date=date(self.current_year, idx, 2),
                total_days=2,
                reason=f'Reason {idx}',
                status=req_status,
            )

        # Create 1 leave request for emp2
        LeaveRequest.objects.create(
            employee=self.emp2,
            leave_type=self.casual,
            start_date=date(self.current_year, 8, 3),
            end_date=date(self.current_year, 8, 4),
            total_days=2,
            reason='Other employee leave',
            status=LeaveRequest.Status.PENDING,
        )

    def test_employee_gets_200_with_expected_structure(self):
        self.client.force_authenticate(user=self.emp1_user)
        response = self.client.get(self.dashboard_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['year'], self.current_year)
        self.assertEqual(response.data['profile']['employee_code'], 'DEMP01')
        self.assertEqual(response.data['profile']['manager_name'], 'Dashboard Manager')
        self.assertIn('summary', response.data)
        self.assertIn('leave_balances', response.data)
        self.assertIn('recent_requests', response.data)

    def test_manager_is_denied(self):
        self.client.force_authenticate(user=self.mgr_user)
        response = self.client.get(self.dashboard_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_is_denied(self):
        self.client.force_authenticate(user=self.adm_user)
        response = self.client.get(self.dashboard_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_request_is_denied(self):
        response = self.client.get(self.dashboard_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_employee_sees_only_own_data_even_with_employee_id_param(self):
        self.client.force_authenticate(user=self.emp1_user)
        response = self.client.get(f'{self.dashboard_url}?employee_id={self.emp2.id}')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['profile']['id'], self.emp1.id)
        self.assertEqual(response.data['summary']['total_requests'], 6)
        for req in response.data['recent_requests']:
            self.assertNotEqual(req['reason'], 'Other employee leave')

    def test_leave_balance_calculations_are_correct(self):
        self.client.force_authenticate(user=self.emp1_user)
        response = self.client.get(self.dashboard_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['summary']['total_allocated_days'], 21)
        self.assertEqual(response.data['summary']['total_used_days'], 6)
        self.assertEqual(response.data['summary']['total_remaining_days'], 15)
        self.assertEqual(len(response.data['leave_balances']), 2)

        annual_balance = next(
            b for b in response.data['leave_balances'] if b['leave_type_name'] == 'Annual'
        )
        self.assertEqual(annual_balance['allocated_days'], 14)
        self.assertEqual(annual_balance['used_days'], 4)
        self.assertEqual(annual_balance['remaining_days'], 10)

    def test_request_counts_are_correct(self):
        self.client.force_authenticate(user=self.emp1_user)
        response = self.client.get(self.dashboard_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        summary = response.data['summary']
        self.assertEqual(summary['total_requests'], 6)
        self.assertEqual(summary['pending_requests'], 2)
        self.assertEqual(summary['approved_requests'], 2)
        self.assertEqual(summary['rejected_requests'], 1)
        self.assertEqual(summary['cancelled_requests'], 1)

    def test_recent_requests_limited_to_five(self):
        self.client.force_authenticate(user=self.emp1_user)
        response = self.client.get(self.dashboard_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['recent_requests']), 5)

    def test_year_filtering_works(self):
        self.client.force_authenticate(user=self.emp1_user)
        prev_year = self.current_year - 1
        response = self.client.get(f'{self.dashboard_url}?year={prev_year}')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['year'], prev_year)
        self.assertEqual(response.data['summary']['total_allocated_days'], 10)
        self.assertEqual(response.data['summary']['total_used_days'], 5)
        self.assertEqual(response.data['summary']['total_remaining_days'], 5)
        self.assertEqual(len(response.data['leave_balances']), 1)

    def test_invalid_year_is_rejected(self):
        self.client.force_authenticate(user=self.emp1_user)
        for bad_year in ('abc', '26', '1800', '2200'):
            response = self.client.get(f'{self.dashboard_url}?year={bad_year}')
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
