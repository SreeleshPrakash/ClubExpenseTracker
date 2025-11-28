from django.contrib.auth import get_user_model
from .models import Notification

User = get_user_model()


def create_notification(user, notification_type, title, message, related_object_type=None, related_object_id=None):
    """Helper function to create notifications"""
    return Notification.objects.create(
        user=user,
        type=notification_type,
        title=title,
        message=message,
        related_object_type=related_object_type,
        related_object_id=related_object_id
    )


def notify_expense_edit_requested(expense):
    """Notify admins when expense edit is requested"""
    from django.contrib.auth import get_user_model
    User = get_user_model()
    admins = User.objects.filter(is_admin=True)
    
    for admin in admins:
        create_notification(
            user=admin,
            notification_type='expense_approval_request',
            title=f'Expense Edit Request: {expense.title}',
            message=f'{expense.paid_by.name or expense.paid_by.email} has requested to edit expense "{expense.title}"',
            related_object_type='expense',
            related_object_id=expense.id
        )


def notify_expense_edit_approved(expense):
    """Notify user when expense edit is approved"""
    if expense.edit_requested_by:
        create_notification(
            user=expense.edit_requested_by,
            notification_type='expense_approval_approved',
            title=f'Expense Edit Approved: {expense.title}',
            message=f'Your request to edit expense "{expense.title}" has been approved. You can now edit it.',
            related_object_type='expense',
            related_object_id=expense.id
        )


def notify_expense_edit_rejected(expense):
    """Notify user when expense edit is rejected"""
    if expense.edit_requested_by:
        create_notification(
            user=expense.edit_requested_by,
            notification_type='expense_approval_rejected',
            title=f'Expense Edit Rejected: {expense.title}',
            message=f'Your request to edit expense "{expense.title}" has been rejected.',
            related_object_type='expense',
            related_object_id=expense.id
        )


def notify_settlement_request(settlement):
    """Notify receiver when settlement is created"""
    create_notification(
        user=settlement.receiver,
        notification_type='settlement_request',
        title=f'Settlement Request: ₹{settlement.amount}',
        message=f'{settlement.payer.name or settlement.payer.email} has sent you a settlement request of ₹{settlement.amount}',
        related_object_type='settlement',
        related_object_id=settlement.id
    )


def notify_settlement_confirmed(settlement):
    """Notify payer when settlement is confirmed"""
    create_notification(
        user=settlement.payer,
        notification_type='settlement_confirmed',
        title=f'Settlement Confirmed: ₹{settlement.amount}',
        message=f'{settlement.receiver.name or settlement.receiver.email} has confirmed your settlement of ₹{settlement.amount}',
        related_object_type='settlement',
        related_object_id=settlement.id
    )


def notify_settlement_rejected(settlement):
    """Notify payer when settlement is rejected"""
    create_notification(
        user=settlement.payer,
        notification_type='settlement_rejected',
        title=f'Settlement Rejected: ₹{settlement.amount}',
        message=f'{settlement.receiver.name or settlement.receiver.email} has rejected your settlement of ₹{settlement.amount}',
        related_object_type='settlement',
        related_object_id=settlement.id
    )

