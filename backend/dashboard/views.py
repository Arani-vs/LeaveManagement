from django.db.models import Count, Q
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from employees.models import Employee
from employees.permissions import IsEmployee
from leave_requests.models import LeaveRequest
from leave_types.models import LeaveBalance

from .serializers import (
    DashboardLeaveBalanceSerializer,
    EmployeeProfileSummarySerializer,
    RecentLeaveRequestSerializer,
)


class EmployeeDashboardView(APIView):
    """Returns dashboard summary data for the currently authenticated EMPLOYEE."""

    permission_classes = [IsEmployee]

    def _parse_year(self, request):
        raw_year = request.query_params.get('year')
        if raw_year is None or raw_year == '':
            return timezone.localdate().year, None

        if not raw_year.isdigit() or len(raw_year) != 4:
            return None, 'Year must be a valid 4-digit calendar year.'

        year = int(raw_year)
        if year < 1900 or year > 2100:
            return None, 'Year must be between 1900 and 2100.'

        return year, None

    def get(self, request):
        year, error_message = self._parse_year(request)
        if error_message:
            return Response(
                {'year': [error_message]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        employee = (
            Employee.objects.select_related('manager')
            .get(pk=request.user.employee_profile.pk)
        )

        leave_balances = (
            LeaveBalance.objects.filter(employee=employee, year=year)
            .select_related('leave_type')
            .order_by('leave_type__name')
        )

        total_allocated = sum(b.allocated_days for b in leave_balances)
        total_used = sum(b.used_days for b in leave_balances)
        total_remaining = total_allocated - total_used

        request_counts = LeaveRequest.objects.filter(employee=employee).aggregate(
            total_requests=Count('id'),
            pending_requests=Count('id', filter=Q(status=LeaveRequest.Status.PENDING)),
            approved_requests=Count('id', filter=Q(status=LeaveRequest.Status.APPROVED)),
            rejected_requests=Count('id', filter=Q(status=LeaveRequest.Status.REJECTED)),
            cancelled_requests=Count('id', filter=Q(status=LeaveRequest.Status.CANCELLED)),
        )

        recent_requests = (
            LeaveRequest.objects.filter(employee=employee)
            .select_related('leave_type')
            .order_by('-created_at', '-id')[:5]
        )

        payload = {
            'year': year,
            'profile': EmployeeProfileSummarySerializer(employee).data,
            'summary': {
                'total_requests': request_counts['total_requests'],
                'pending_requests': request_counts['pending_requests'],
                'approved_requests': request_counts['approved_requests'],
                'rejected_requests': request_counts['rejected_requests'],
                'cancelled_requests': request_counts['cancelled_requests'],
                'total_allocated_days': total_allocated,
                'total_used_days': total_used,
                'total_remaining_days': total_remaining,
            },
            'leave_balances': DashboardLeaveBalanceSerializer(
                leave_balances, many=True
            ).data,
            'recent_requests': RecentLeaveRequestSerializer(
                recent_requests, many=True
            ).data,
        }
        return Response(payload, status=status.HTTP_200_OK)
