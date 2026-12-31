from collections import defaultdict
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F

from leave_requests.models import LeaveRequest
from leave_types.models import LeaveBalance

from .models import LeaveApproval


def _split_working_days_by_year(start_date, end_date):
    """Return a {year: working_days} map counting Monday-Friday inclusively."""
    if end_date < start_date:
        raise ValidationError({'end_date': 'End date cannot be earlier than start date.'})

    days_by_year = defaultdict(int)
    current_date = start_date
    while current_date <= end_date:
        if current_date.weekday() < 5:
            days_by_year[current_date.year] += 1
        current_date += timedelta(days=1)

    if not days_by_year:
        raise ValidationError(
            {'end_date': 'Leave request must include at least one working day (Monday-Friday).'}
        )

    return dict(days_by_year)


def decide_leave_request(leave_request_id, approver, decision, comment=''):
    """Atomically approve or reject a pending LeaveRequest and update yearly LeaveBalance."""
    if decision not in (LeaveApproval.Decision.APPROVED, LeaveApproval.Decision.REJECTED):
        raise ValidationError({'decision': 'Decision must be APPROVED or REJECTED.'})

    if approver is None or not approver.is_active:
        raise ValidationError({'approver': 'Approver must be an active employee.'})

    normalized_comment = comment or ''

    with transaction.atomic():
        try:
            leave_request = (
                LeaveRequest.objects.select_for_update()
                .select_related('employee', 'leave_type')
                .get(pk=leave_request_id)
            )
        except LeaveRequest.DoesNotExist as exc:
            raise ValidationError({'leave_request': 'Leave request not found.'}) from exc

        if LeaveApproval.objects.filter(leave_request_id=leave_request.id).exists():
            raise ValidationError(
                {'leave_request': 'A decision has already been recorded for this leave request.'}
            )

        if leave_request.status != LeaveRequest.Status.PENDING:
            raise ValidationError(
                {'leave_request': 'Only PENDING leave requests can receive an approval decision.'}
            )

        approval = LeaveApproval(
            leave_request=leave_request,
            approver=approver,
            decision=decision,
            comment=normalized_comment,
        )
        approval.full_clean()

        if decision == LeaveApproval.Decision.APPROVED:
            days_by_year = _split_working_days_by_year(
                leave_request.start_date,
                leave_request.end_date,
            )
            total_working_days = sum(days_by_year.values())

            balances = (
                LeaveBalance.objects.select_for_update()
                .filter(
                    employee_id=leave_request.employee_id,
                    leave_type_id=leave_request.leave_type_id,
                    year__in=days_by_year.keys(),
                )
            )
            balances_by_year = {balance.year: balance for balance in balances}

            for year, days_needed in days_by_year.items():
                balance = balances_by_year.get(year)
                if balance is None:
                    raise ValidationError(
                        {
                            'leave_balance': (
                                f'No leave balance found for {leave_request.leave_type.name} '
                                f'in {year}.'
                            )
                        }
                    )
                if balance.remaining_days < days_needed:
                    raise ValidationError(
                        {
                            'leave_balance': (
                                f'Insufficient leave balance for {leave_request.leave_type.name} '
                                f'in {year} ({balance.remaining_days} remaining, {days_needed} needed).'
                            )
                        }
                    )

            for year, days_needed in days_by_year.items():
                balance = balances_by_year[year]
                LeaveBalance.objects.filter(pk=balance.pk).update(
                    used_days=F('used_days') + days_needed
                )

            leave_request.status = LeaveRequest.Status.APPROVED
            leave_request.total_days = total_working_days
            leave_request.save(update_fields=['status', 'total_days', 'updated_at'])
        else:
            leave_request.status = LeaveRequest.Status.REJECTED
            leave_request.save(update_fields=['status', 'updated_at'])

        approval.save()
        return approval
