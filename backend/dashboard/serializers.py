from rest_framework import serializers

from employees.models import Employee
from leave_requests.models import LeaveRequest
from leave_types.models import LeaveBalance


class EmployeeProfileSummarySerializer(serializers.ModelSerializer):
    """Read-only summary serializer for the authenticated employee profile."""

    manager_name = serializers.SerializerMethodField()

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
            'manager_name',
            'date_joined',
        )
        read_only_fields = fields

    def get_manager_name(self, obj):
        if obj.manager is None:
            return None
        return obj.manager.full_name


class DashboardLeaveBalanceSerializer(serializers.ModelSerializer):
    """Read-only serializer for yearly employee leave balances."""

    leave_type_id = serializers.IntegerField(source='leave_type.id', read_only=True)
    leave_type_name = serializers.CharField(source='leave_type.name', read_only=True)
    remaining_days = serializers.IntegerField(read_only=True)

    class Meta:
        model = LeaveBalance
        fields = (
            'leave_type_id',
            'leave_type_name',
            'year',
            'allocated_days',
            'used_days',
            'remaining_days',
        )
        read_only_fields = fields


class RecentLeaveRequestSerializer(serializers.ModelSerializer):
    """Read-only serializer for the employee's recent leave requests."""

    leave_type_name = serializers.CharField(source='leave_type.name', read_only=True)

    class Meta:
        model = LeaveRequest
        fields = (
            'id',
            'leave_type_name',
            'start_date',
            'end_date',
            'total_days',
            'reason',
            'status',
            'created_at',
        )
        read_only_fields = fields
