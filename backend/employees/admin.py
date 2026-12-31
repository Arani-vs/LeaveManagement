from django.contrib import admin
from .models import Employee


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        'employee_code',
        'full_name',
        'email',
        'department',
        'role',
        'manager',
        'is_active',
    )
    search_fields = (
        'employee_code',
        'full_name',
        'email',
        'department',
        'user__username',
    )
    list_filter = ('role', 'department', 'is_active', 'date_joined')
    ordering = ('employee_code',)
