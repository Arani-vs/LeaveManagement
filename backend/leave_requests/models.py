from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import models


def calculate_working_days(start_date, end_date):
    """Return the inclusive count of Monday-Friday days between start_date and end_date."""
    if end_date < start_date:
        raise ValueError('end_date cannot be earlier than start_date.')

    working_days = 0
    current_date = start_date
    while current_date <= end_date:
        if current_date.weekday() < 5:
            working_days += 1
        current_date += timedelta(days=1)
    return working_days


class LeaveRequest(models.Model):
    """Represents a staff leave application with backend working-day and overlap validation."""

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'
        CANCELLED = 'CANCELLED', 'Cancelled'

    id = models.BigAutoField(primary_key=True)
    employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.CASCADE,
        related_name='leave_requests',
    )
    leave_type = models.ForeignKey(
        'leave_types.LeaveType',
        on_delete=models.PROTECT,
        related_name='leave_requests',
    )
    start_date = models.DateField()
    end_date = models.DateField()
    total_days = models.PositiveIntegerField(default=0)
    reason = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def clean(self):
        super().clean()
        errors = {}

        if self.start_date and self.end_date:
            if self.end_date < self.start_date:
                errors['end_date'] = 'End date cannot be earlier than start date.'
            else:
                working_days = calculate_working_days(self.start_date, self.end_date)
                if working_days == 0:
                    errors['end_date'] = (
                        'Selected date range must include at least one working day (Monday-Friday).'
                    )
                else:
                    # Always compute total_days on the backend; ignore client-supplied values.
                    self.total_days = working_days

        if self.leave_type_id and self.leave_type.requires_reason and not self.reason.strip():
            errors['reason'] = 'Reason is required for the selected leave type.'

        if (
            self.employee_id
            and self.start_date
            and self.end_date
            and self.end_date >= self.start_date
            and self.status in (self.Status.PENDING, self.Status.APPROVED)
        ):
            overlapping_qs = LeaveRequest.objects.filter(
                employee_id=self.employee_id,
                status__in=[self.Status.PENDING, self.Status.APPROVED],
                start_date__lte=self.end_date,
                end_date__gte=self.start_date,
            )
            if self.pk:
                overlapping_qs = overlapping_qs.exclude(pk=self.pk)
            if overlapping_qs.exists():
                errors['__all__'] = (
                    'This leave request overlaps with an existing pending or approved request.'
                )

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return (
            f'{self.employee.employee_code} - {self.leave_type.name} '
            f'({self.start_date} to {self.end_date}, {self.status})'
        )
