from django.contrib import admin
from .models import LeaveBalance, LeaveType


@admin.register(LeaveType)
class LeaveTypeAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'default_days_per_year',
        'is_paid',
        'requires_reason',
        'is_active',
    )
    search_fields = ('name', 'description')
    list_filter = ('is_paid', 'requires_reason', 'is_active')
    ordering = ('name',)


@admin.register(LeaveBalance)
class LeaveBalanceAdmin(admin.ModelAdmin):
    list_display = (
        'employee',
        'leave_type',
        'year',
        'allocated_days',
        'used_days',
        'remaining_days',
    )
    search_fields = (
        'employee__employee_code',
        'employee__full_name',
        'leave_type__name',
    )
    list_filter = ('year', 'leave_type', 'employee__department')
    readonly_fields = ('remaining_days',)
    ordering = ('-year', 'employee__employee_code', 'leave_type__name')
