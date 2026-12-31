from django.core.exceptions import ValidationError
from django.db import models


class LeaveApproval(models.Model):
    """Records a manager or admin approval/rejection decision for a LeaveRequest."""

    class Decision(models.TextChoices):
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    id = models.BigAutoField(primary_key=True)
    leave_request = models.OneToOneField(
        'leave_requests.LeaveRequest',
        on_delete=models.CASCADE,
        related_name='approval',
    )
    approver = models.ForeignKey(
        'employees.Employee',
        on_delete=models.PROTECT,
        related_name='leave_approvals',
    )
    decision = models.CharField(
        max_length=20,
        choices=Decision.choices,
    )
    comment = models.TextField(blank=True)
    decided_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-decided_at']

    def clean(self):
        super().clean()
        errors = {}

        if self.decision == self.Decision.REJECTED and not self.comment.strip():
            errors['comment'] = 'A comment is required when rejecting a leave request.'

        if self.leave_request_id and self.approver_id:
            if not self.pk and self.leave_request.status != 'PENDING':
                errors['leave_request'] = (
                    'Only PENDING leave requests can receive an approval decision.'
                )

            if self.approver_id == self.leave_request.employee_id:
                errors['approver'] = (
                    'An employee cannot approve or reject their own leave request.'
                )
            else:
                is_admin = self.approver.role == 'ADMIN'
                is_assigned_manager = (
                    self.approver.role == 'MANAGER'
                    and self.leave_request.employee.manager_id == self.approver_id
                )
                if not (is_admin or is_assigned_manager):
                    errors['approver'] = (
                        'Only the assigned manager or an ADMIN can decide this request.'
                    )

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return (
            f'{self.leave_request.employee.employee_code} - '
            f'{self.decision} by {self.approver.employee_code}'
        )
