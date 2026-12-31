from datetime import date
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase

from employees.models import Employee
from leave_requests.models import LeaveRequest
from leave_types.models import LeaveBalance, LeaveType

from .models import LeaveApproval
from .services import decide_leave_request


class DecideLeaveRequestServiceTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_user(username='admin1', password='pw')
        self.manager_user = User.objects.create_user(username='mgr1', password='pw')
        self.other_manager_user = User.objects.create_user(username='mgr2', password='pw')
        self.emp_user = User.objects.create_user(username='emp1', password='pw')

        self.admin = Employee.objects.create(
            user=self.admin_user,
            employee_code='ADM001',
            full_name='Admin User',
            email='admin@example.com',
            department='HR',
            role=Employee.Role.ADMIN,
            date_joined=date(2024, 1, 1),
        )
        self.manager = Employee.objects.create(
            user=self.manager_user,
            employee_code='MGR001',
            full_name='Assigned Manager',
            email='mgr1@example.com',
            department='Engineering',
            role=Employee.Role.MANAGER,
            date_joined=date(2024, 1, 1),
        )
        self.other_manager = Employee.objects.create(
            user=self.other_manager_user,
            employee_code='MGR002',
            full_name='Other Manager',
            email='mgr2@example.com',
            department='Sales',
            role=Employee.Role.MANAGER,
            date_joined=date(2024, 1, 1),
        )
        self.employee = Employee.objects.create(
            user=self.emp_user,
            employee_code='EMP001',
            full_name='Staff Member',
            email='emp1@example.com',
            department='Engineering',
            role=Employee.Role.EMPLOYEE,
            manager=self.manager,
            date_joined=date(2025, 1, 1),
        )

        self.annual_leave = LeaveType.objects.create(
            name='Annual',
            default_days_per_year=14,
            is_paid=True,
            requires_reason=True,
        )
        self.balance_2026 = LeaveBalance.objects.create(
            employee=self.employee,
            leave_type=self.annual_leave,
            year=2026,
            allocated_days=10,
            used_days=2,
        )

        # Mon 2026-06-01 to Fri 2026-06-05 -> 5 working days
        self.leave_request = LeaveRequest.objects.create(
            employee=self.employee,
            leave_type=self.annual_leave,
            start_date=date(2026, 6, 1),
            end_date=date(2026, 6, 5),
            total_days=5,
            reason='Family vacation',
            status=LeaveRequest.Status.PENDING,
        )

    def test_successful_approval_updates_status_and_balance(self):
        approval = decide_leave_request(
            self.leave_request.id,
            self.manager,
            LeaveApproval.Decision.APPROVED,
            comment='Approved for June.',
        )

        self.leave_request.refresh_from_db()
        self.balance_2026.refresh_from_db()

        self.assertEqual(approval.decision, LeaveApproval.Decision.APPROVED)
        self.assertEqual(self.leave_request.status, LeaveRequest.Status.APPROVED)
        self.assertEqual(self.balance_2026.used_days, 7)

    def test_successful_rejection_updates_status_without_deducting_balance(self):
        approval = decide_leave_request(
            self.leave_request.id,
            self.manager,
            LeaveApproval.Decision.REJECTED,
            comment='Project deadline conflict.',
        )

        self.leave_request.refresh_from_db()
        self.balance_2026.refresh_from_db()

        self.assertEqual(approval.decision, LeaveApproval.Decision.REJECTED)
        self.assertEqual(self.leave_request.status, LeaveRequest.Status.REJECTED)
        self.assertEqual(self.balance_2026.used_days, 2)

    def test_rejection_without_comment_fails(self):
        with self.assertRaises(ValidationError):
            decide_leave_request(
                self.leave_request.id,
                self.manager,
                LeaveApproval.Decision.REJECTED,
                comment='   ',
            )

        self.leave_request.refresh_from_db()
        self.assertEqual(self.leave_request.status, LeaveRequest.Status.PENDING)
        self.assertFalse(LeaveApproval.objects.exists())

    def test_unauthorized_approver_fails(self):
        with self.assertRaises(ValidationError):
            decide_leave_request(
                self.leave_request.id,
                self.other_manager,
                LeaveApproval.Decision.APPROVED,
            )

        self.leave_request.refresh_from_db()
        self.balance_2026.refresh_from_db()
        self.assertEqual(self.leave_request.status, LeaveRequest.Status.PENDING)
        self.assertEqual(self.balance_2026.used_days, 2)

    def test_employee_self_approval_fails(self):
        manager_request = LeaveRequest.objects.create(
            employee=self.manager,
            leave_type=self.annual_leave,
            start_date=date(2026, 7, 6),
            end_date=date(2026, 7, 7),
            total_days=2,
            reason='Personal',
            status=LeaveRequest.Status.PENDING,
        )
        LeaveBalance.objects.create(
            employee=self.manager,
            leave_type=self.annual_leave,
            year=2026,
            allocated_days=14,
            used_days=0,
        )

        with self.assertRaises(ValidationError):
            decide_leave_request(
                manager_request.id,
                self.manager,
                LeaveApproval.Decision.APPROVED,
            )

        manager_request.refresh_from_db()
        self.assertEqual(manager_request.status, LeaveRequest.Status.PENDING)

    def test_non_pending_request_fails(self):
        self.leave_request.status = LeaveRequest.Status.CANCELLED
        self.leave_request.save(update_fields=['status'])

        with self.assertRaises(ValidationError):
            decide_leave_request(
                self.leave_request.id,
                self.admin,
                LeaveApproval.Decision.APPROVED,
            )

        self.assertFalse(LeaveApproval.objects.exists())

    def test_insufficient_leave_balance_fails(self):
        self.balance_2026.used_days = 8  # only 2 remaining, request needs 5
        self.balance_2026.save(update_fields=['used_days'])

        with self.assertRaises(ValidationError):
            decide_leave_request(
                self.leave_request.id,
                self.manager,
                LeaveApproval.Decision.APPROVED,
            )

        self.leave_request.refresh_from_db()
        self.balance_2026.refresh_from_db()
        self.assertEqual(self.leave_request.status, LeaveRequest.Status.PENDING)
        self.assertEqual(self.balance_2026.used_days, 8)
        self.assertFalse(LeaveApproval.objects.exists())

    def test_missing_yearly_leave_balance_fails(self):
        request_2027 = LeaveRequest.objects.create(
            employee=self.employee,
            leave_type=self.annual_leave,
            start_date=date(2027, 2, 1),
            end_date=date(2027, 2, 3),
            total_days=3,
            reason='Trip',
            status=LeaveRequest.Status.PENDING,
        )

        with self.assertRaises(ValidationError):
            decide_leave_request(
                request_2027.id,
                self.admin,
                LeaveApproval.Decision.APPROVED,
            )

        request_2027.refresh_from_db()
        self.assertEqual(request_2027.status, LeaveRequest.Status.PENDING)
        self.assertFalse(LeaveApproval.objects.exists())

    def test_duplicate_approval_fails_without_double_deduction(self):
        decide_leave_request(
            self.leave_request.id,
            self.manager,
            LeaveApproval.Decision.APPROVED,
        )

        with self.assertRaises(ValidationError):
            decide_leave_request(
                self.leave_request.id,
                self.admin,
                LeaveApproval.Decision.APPROVED,
            )

        self.balance_2026.refresh_from_db()
        self.assertEqual(self.balance_2026.used_days, 7)
        self.assertEqual(LeaveApproval.objects.filter(leave_request=self.leave_request).count(), 1)

    def test_cross_year_leave_balance_deduction(self):
        balance_2027 = LeaveBalance.objects.create(
            employee=self.employee,
            leave_type=self.annual_leave,
            year=2027,
            allocated_days=14,
            used_days=0,
        )
        # Wed Dec 30, 2026 - Mon Jan 4, 2027:
        # 2026: Dec 30 (Wed), Dec 31 (Thu) -> 2 working days
        # 2027: Jan 1 (Fri), Jan 2-3 (Sat/Sun excluded), Jan 4 (Mon) -> 2 working days
        cross_year_request = LeaveRequest.objects.create(
            employee=self.employee,
            leave_type=self.annual_leave,
            start_date=date(2026, 12, 30),
            end_date=date(2027, 1, 4),
            total_days=4,
            reason='Year-end break',
            status=LeaveRequest.Status.PENDING,
        )

        approval = decide_leave_request(
            cross_year_request.id,
            self.manager,
            LeaveApproval.Decision.APPROVED,
        )

        cross_year_request.refresh_from_db()
        self.balance_2026.refresh_from_db()
        balance_2027.refresh_from_db()

        self.assertEqual(approval.decision, LeaveApproval.Decision.APPROVED)
        self.assertEqual(cross_year_request.status, LeaveRequest.Status.APPROVED)
        self.assertEqual(self.balance_2026.used_days, 4)
        self.assertEqual(balance_2027.used_days, 2)

    def test_transaction_rollback_when_error_occurs(self):
        LeaveBalance.objects.create(
            employee=self.employee,
            leave_type=self.annual_leave,
            year=2027,
            allocated_days=14,
            used_days=0,
        )
        with patch.object(LeaveApproval, 'save', side_effect=RuntimeError('Simulated DB failure')):
            with self.assertRaises(RuntimeError):
                decide_leave_request(
                    self.leave_request.id,
                    self.manager,
                    LeaveApproval.Decision.APPROVED,
                )

        self.leave_request.refresh_from_db()
        self.balance_2026.refresh_from_db()
        self.assertEqual(self.leave_request.status, LeaveRequest.Status.PENDING)
        self.assertEqual(self.balance_2026.used_days, 2)
        self.assertFalse(LeaveApproval.objects.exists())
