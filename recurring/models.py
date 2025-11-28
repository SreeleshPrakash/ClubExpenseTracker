from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from decimal import Decimal
from datetime import date, timedelta

User = get_user_model()


class RecurringRule(models.Model):
    FREQUENCY_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]
    
    TYPE_CHOICES = [
        ('rent', 'Rent'),
        ('electricity', 'Electricity'),
        ('water', 'Water'),
        ('other', 'Other'),
    ]
    
    PAYMENT_TYPE_CHOICES = [
        ('fixed_person', 'Fixed Person'),
        ('rotate_members', 'Rotate Among Members'),
    ]
    
    WEEK_DAY_CHOICES = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]
    
    title = models.CharField(max_length=255)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='other')
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES, default='monthly')
    frequency_count = models.PositiveIntegerField(default=1, help_text='Frequency multiplier (e.g., 2 for every 2 weeks)')
    next_due_date = models.DateField()
    end_date = models.DateField(null=True, blank=True, help_text='Optional end date. If not set, recurring expense continues indefinitely')
    weekly_day = models.IntegerField(choices=WEEK_DAY_CHOICES, null=True, blank=True, help_text='Day of week for weekly frequency (0=Monday, 6=Sunday)')
    monthly_date = models.IntegerField(null=True, blank=True, help_text='Date of month for monthly frequency (1-28 or -1 for month end)')
    payment_type = models.CharField(max_length=20, choices=PAYMENT_TYPE_CHOICES, default='fixed_person')
    rotation_member_count = models.PositiveIntegerField(null=True, blank=True, help_text='Number of members to rotate at a time (for rotate_members payment type)')
    split_equal = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['next_due_date']
    
    def __str__(self):
        return f"{self.title} - ₹{self.amount} ({self.frequency})"
    
    def calculate_next_due(self):
        """Calculate next due date based on frequency and frequency_count"""
        count = self.frequency_count or 1
        
        if self.frequency == 'daily':
            return self.next_due_date + timedelta(days=1 * count)
        elif self.frequency == 'weekly':
            # If weekly_day is set, find next occurrence of that day
            if self.weekly_day is not None:
                current_date = self.next_due_date
                days_ahead = (self.weekly_day - current_date.weekday()) % 7
                if days_ahead == 0:  # If today is the target day, go to next week
                    days_ahead = 7 * count
                else:
                    days_ahead = days_ahead + (7 * (count - 1))
                return current_date + timedelta(days=days_ahead)
            else:
                return self.next_due_date + timedelta(weeks=1 * count)
        elif self.frequency == 'monthly':
            # If monthly_date is set, use it
            if self.monthly_date is not None:
                current_date = self.next_due_date
                # Calculate next month
                if current_date.month == 12:
                    next_month = 1
                    next_year = current_date.year + 1
                else:
                    next_month = current_date.month + count
                    next_year = current_date.year
                    if next_month > 12:
                        next_month = next_month - 12
                        next_year = next_year + 1
                
                # Handle month end (-1) or specific date (1-28)
                if self.monthly_date == -1:
                    # Month end - get last day of next month
                    if next_month == 12:
                        month_end = date(next_year + 1, 1, 1) - timedelta(days=1)
                    else:
                        month_end = date(next_year, next_month + 1, 1) - timedelta(days=1)
                    return month_end
                else:
                    # Specific date (1-28)
                    try:
                        return date(next_year, next_month, self.monthly_date)
                    except ValueError:
                        # If date doesn't exist (e.g., Feb 30), use last day of month
                        if next_month == 12:
                            return date(next_year + 1, 1, 1) - timedelta(days=1)
                        else:
                            return date(next_year, next_month + 1, 1) - timedelta(days=1)
            else:
                # Default: add approximately 30 days * count
                return self.next_due_date + timedelta(days=30 * count)
        elif self.frequency == 'yearly':
            current_date = self.next_due_date
            return date(current_date.year + count, current_date.month, current_date.day)
        
        return self.next_due_date


class RecurringPaymentMember(models.Model):
    """Many-to-many relationship for fixed payment members"""
    rule = models.ForeignKey(RecurringRule, on_delete=models.CASCADE, related_name='payment_members')
    member = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recurring_payment_rules')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['rule', 'member']
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.rule.title} - {self.member.email}"


class WaterRotation(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('skipped', 'Skipped'),
    ]
    
    rule = models.ForeignKey(RecurringRule, on_delete=models.CASCADE, related_name='rotations', limit_choices_to={'type': 'water'})
    assigned_member = models.ForeignKey(User, on_delete=models.CASCADE, related_name='water_rotations')
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['due_date']
        unique_together = ['rule', 'due_date']
    
    def __str__(self):
        return f"{self.rule.title} - {self.assigned_member.email} ({self.due_date})"


class RecurringLog(models.Model):
    rule = models.ForeignKey(RecurringRule, on_delete=models.CASCADE, related_name='logs')
    expense = models.ForeignKey('expenses.Expense', on_delete=models.SET_NULL, null=True, blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    success = models.BooleanField(default=True)
    error_message = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-generated_at']
    
    def __str__(self):
        return f"{self.rule.title} - {self.generated_at}"


class ElectricityBill(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('entered', 'Entered'),
        ('processed', 'Processed'),
    ]
    
    period_start_date = models.DateField()
    period_end_date = models.DateField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))], null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    entered_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='electricity_bills_entered', null=True, blank=True)
    entered_at = models.DateTimeField(null=True, blank=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    expense = models.ForeignKey('expenses.Expense', on_delete=models.SET_NULL, null=True, blank=True, related_name='electricity_bill')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-period_start_date']
        unique_together = ['period_start_date', 'period_end_date']
        indexes = [
            models.Index(fields=['status', 'period_start_date']),
        ]
    
    def __str__(self):
        return f"Electricity Bill - {self.period_start_date} to {self.period_end_date} ({self.status})"
