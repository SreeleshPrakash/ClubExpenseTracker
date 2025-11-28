"""
Utilities for Electricity Bill Management
"""
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import date, datetime, timedelta
from decimal import Decimal
from .models import ElectricityBill
from expenses.models import Category, Expense, ExpenseShare
from notifications.utils import create_notification

User = get_user_model()


def get_next_electricity_period(base_date=None):
    """
    Calculate the next 2-month electricity billing period.
    Periods: Jan-Feb, Mar-Apr, May-Jun, Jul-Aug, Sep-Oct, Nov-Dec
    
    Args:
        base_date: Base date to calculate from (default: today)
    
    Returns:
        tuple: (period_start_date, period_end_date)
    """
    if base_date is None:
        base_date = date.today()
    
    # Determine which 2-month period we're in
    month = base_date.month
    year = base_date.year
    
    # Map months to period starts (1=Jan, 3=Mar, 5=May, 7=Jul, 9=Sep, 11=Nov)
    if month in [1, 2]:
        period_start = date(year, 1, 1)
        period_end = date(year, 2, 28) if not (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)) else date(year, 2, 29)
    elif month in [3, 4]:
        period_start = date(year, 3, 1)
        period_end = date(year, 4, 30)
    elif month in [5, 6]:
        period_start = date(year, 5, 1)
        period_end = date(year, 6, 30)
    elif month in [7, 8]:
        period_start = date(year, 7, 1)
        period_end = date(year, 8, 31)
    elif month in [9, 10]:
        period_start = date(year, 9, 1)
        period_end = date(year, 10, 31)
    elif month in [11, 12]:
        period_start = date(year, 11, 1)
        period_end = date(year, 12, 31)
    else:
        period_start = date(year, 1, 1)
        period_end = date(year, 2, 28)
    
    return period_start, period_end


def get_current_electricity_period():
    """Get the current 2-month period based on today's date"""
    return get_next_electricity_period()


def should_create_electricity_notification():
    """
    Check if we should create a notification for electricity bill entry.
    Notification should be created on day 1 of every alternative 2-month period.
    
    Returns:
        tuple: (should_create: bool, period_start: date, period_end: date)
    """
    today = date.today()
    
    # Only create notification on day 1 of the month
    if today.day != 1:
        return False, None, None
    
    # Get current period
    period_start, period_end = get_current_electricity_period()
    
    # Check if notification already exists for this period
    existing_bill = ElectricityBill.objects.filter(
        period_start_date=period_start,
        period_end_date=period_end
    ).first()
    
    if existing_bill and existing_bill.status != 'pending':
        # Already processed or entered
        return False, None, None
    
    # Check if notification already sent (check for pending bill)
    if existing_bill and existing_bill.status == 'pending':
        # Check if notification exists
        from notifications.models import Notification
        notification_exists = Notification.objects.filter(
            type='electricity_bill_entry_reminder',
            electricity_bill=existing_bill,
            is_read=False
        ).exists()
        
        if notification_exists:
            return False, None, None
    
    # Create or get pending bill
    if not existing_bill:
        existing_bill = ElectricityBill.objects.create(
            period_start_date=period_start,
            period_end_date=period_end,
            status='pending'
        )
    
    return True, period_start, period_end


def check_and_create_electricity_notification():
    """
    Check if it's time to create electricity bill notification and create it.
    Called by scheduled task.
    
    Returns:
        dict: Result with created flag and details
    """
    should_create, period_start, period_end = should_create_electricity_notification()
    
    if not should_create:
        return {
            'created': False,
            'message': 'No notification needed at this time'
        }
    
    # Get or create electricity bill for this period
    electricity_bill = ElectricityBill.objects.filter(
        period_start_date=period_start,
        period_end_date=period_end
    ).first()
    
    if not electricity_bill:
        electricity_bill = ElectricityBill.objects.create(
            period_start_date=period_start,
            period_end_date=period_end,
            status='pending'
        )
    
    # Get all admin users
    admins = User.objects.filter(is_admin=True, is_active=True)
    
    if not admins.exists():
        return {
            'created': False,
            'message': 'No active admin users found'
        }
    
    # Create notifications for all admins
    notifications_created = 0
    for admin in admins:
        from notifications.models import Notification
        notification = Notification.objects.create(
            user=admin,
            type='electricity_bill_entry_reminder',
            title=f'Electricity Bill Entry Required - {period_start.strftime("%b %Y")}',
            message=f'Please enter the electricity bill amount for the period {period_start.strftime("%b %d, %Y")} to {period_end.strftime("%b %d, %Y")}.',
            related_object_type='electricity_bill',
            related_object_id=electricity_bill.id,
            electricity_bill=electricity_bill
        )
        notifications_created += 1
    
    return {
        'created': True,
        'notifications_created': notifications_created,
        'period_start': period_start.isoformat(),
        'period_end': period_end.isoformat(),
        'electricity_bill_id': electricity_bill.id
    }


def process_electricity_bill(amount, admin_user, period_start_date=None, period_end_date=None):
    """
    Process electricity bill: Split amount, create expense, send notifications.
    
    Args:
        amount: Total electricity bill amount
        admin_user: Admin user entering the bill
        period_start_date: Period start date (optional, will calculate if not provided)
        period_end_date: Period end date (optional, will calculate if not provided)
    
    Returns:
        dict: Result with expense and bill details
    """
    if period_start_date is None or period_end_date is None:
        period_start, period_end = get_current_electricity_period()
    else:
        period_start = period_start_date
        period_end = period_end_date
    
    # Validate amount
    if amount <= 0:
        raise ValueError('Electricity bill amount must be greater than 0')
    
    # Get or create electricity bill
    electricity_bill, created = ElectricityBill.objects.get_or_create(
        period_start_date=period_start,
        period_end_date=period_end,
        defaults={
            'status': 'pending',
            'total_amount': Decimal(str(amount))
        }
    )
    
    # Check if already processed
    if electricity_bill.status == 'processed':
        raise ValueError(f'Electricity bill for period {period_start} to {period_end} has already been processed')
    
    # Update bill with amount and entered info
    electricity_bill.total_amount = Decimal(str(amount))
    electricity_bill.entered_by = admin_user
    electricity_bill.entered_at = timezone.now()
    electricity_bill.status = 'entered'
    electricity_bill.save()
    
    # Get all active members excluding admin
    active_members = list(User.objects.filter(is_active=True).exclude(id=admin_user.id))
    
    if not active_members:
        raise ValueError('No active members found (excluding admin)')
    
    # Calculate split amount
    split_amount = Decimal(str(amount)) / len(active_members)
    
    # Get or create Electricity category
    category, _ = Category.objects.get_or_create(
        name='Electricity',
        defaults={'icon': '💡', 'color': '#FFC107'}
    )
    
    # Determine payer (use admin or first member)
    payer = admin_user
    
    # Create expense
    expense = Expense.objects.create(
        title=f'Electricity Bill - {period_start.strftime("%b %Y")}',
        total_amount=Decimal(str(amount)),
        paid_by=payer,
        category=category,
        date=date.today(),
        split_type='equal',
        notes=f'Electricity bill for period {period_start.strftime("%b %d, %Y")} to {period_end.strftime("%b %d, %Y")}. Split equally among {len(active_members)} members.'
    )
    
    # Create expense shares for all active members
    for member in active_members:
        ExpenseShare.objects.create(
            expense=expense,
            member=member,
            share_amount=split_amount
        )
    
    # Link expense to electricity bill
    electricity_bill.expense = expense
    electricity_bill.status = 'processed'
    electricity_bill.processed_at = timezone.now()
    electricity_bill.save()
    
    # Send notifications to all active members about their split
    for member in active_members:
        create_notification(
            user=member,
            notification_type='electricity_bill_split',
            title=f'Electricity Bill Split - ₹{split_amount:.2f}',
            message=f'Electricity bill of ₹{amount:.2f} for {period_start.strftime("%b %Y")} has been split. Your share is ₹{split_amount:.2f}.',
            related_object_type='expense',
            related_object_id=expense.id
        )
    
    return {
        'success': True,
        'expense_id': expense.id,
        'electricity_bill_id': electricity_bill.id,
        'split_amount': float(split_amount),
        'members_count': len(active_members),
        'notifications_sent': len(active_members)
    }

