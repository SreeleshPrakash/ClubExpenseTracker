"""
Automation tasks for ClubTrack

This module contains scheduled tasks for:
- Generating recurring expenses
- Sending notifications for upcoming bills
- Electricity bill notification checks
- Balance reconciliation

To set up cron jobs, add to crontab:
# Run daily at midnight
0 0 * * * cd /path/to/clubtrack && python manage.py shell -c "from recurring.utils import generate_recurring_expenses; generate_recurring_expenses()"
# Check for electricity bill notifications (runs daily, but only creates on day 1)
0 0 * * * cd /path/to/clubtrack && python manage.py shell -c "from automation.tasks import check_electricity_bill_notifications; check_electricity_bill_notifications()"
"""

from django.utils import timezone
from recurring.utils import generate_recurring_expenses
from recurring.electricity_utils import check_and_create_electricity_notification


def run_recurring_expense_generation():
    """Generate expenses for recurring rules that are due"""
    result = generate_recurring_expenses()
    return result


def send_upcoming_bill_notifications():
    """Send notifications for bills due in the next 3 days"""
    # TODO: Implement notification logic
    pass


def check_electricity_bill_notifications():
    """
    Check if electricity bill notification should be created.
    This should run daily, but will only create notifications on day 1 of 
    every alternative 2-month period.
    """
    result = check_and_create_electricity_notification()
    return result

