from django.db import models


class LeaveType(models.Model):
    """Defines a category of leave and its default yearly entitlement."""

    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    default_days_per_year = models.PositiveIntegerField()
    is_paid = models.BooleanField(default=True)
    requires_reason = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class LeaveBalance(models.Model):
    """Tracks yearly allocated and used leave days per employee and leave type."""

    id = models.BigAutoField(primary_key=True)
    employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.CASCADE,
        related_name='leave_balances',
    )
    leave_type = models.ForeignKey(
        LeaveType,
        on_delete=models.PROTECT,
        related_name='leave_balances',
    )
    year = models.PositiveIntegerField()
    allocated_days = models.PositiveIntegerField()
    used_days = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-year', 'employee__employee_code', 'leave_type__name']
        constraints = [
            models.UniqueConstraint(
                fields=['employee', 'leave_type', 'year'],
                name='unique_employee_leave_type_year',
            ),
        ]

    @property
    def remaining_days(self):
        return self.allocated_days - self.used_days

    def __str__(self):
        return (
            f'{self.employee.employee_code} - {self.leave_type.name} '
            f'({self.year}): {self.remaining_days} days remaining'
        )
