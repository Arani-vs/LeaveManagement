from django.contrib import admin
from .models import LeaveApproval


@admin.register(LeaveApproval)
class LeaveApprovalAdmin(admin.ModelAdmin):
    list_display = (
        'leave_request',
        'approver',
        'decision',
        'decided_at',
    )
    search_fields = (
        'leave_request__employee__employee_code',
        'leave_request__employee__full_name',
        'approver__employee_code',
        'approver__full_name',
        'comment',
    )
    list_filter = ('decision', 'decided_at')
    readonly_fields = ('decided_at',)
    ordering = ('-decided_at',)
