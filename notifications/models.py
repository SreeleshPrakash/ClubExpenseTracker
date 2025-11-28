from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('expense_approval_request', 'Expense Edit Approval Request'),
        ('expense_approval_approved', 'Expense Edit Approved'),
        ('expense_approval_rejected', 'Expense Edit Rejected'),
        ('settlement_request', 'Settlement Request'),
        ('settlement_confirmed', 'Settlement Confirmed'),
        ('settlement_rejected', 'Settlement Rejected'),
        ('electricity_bill_entry_reminder', 'Electricity Bill Entry Reminder'),
        ('electricity_bill_split', 'Electricity Bill Split Notification'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=255)
    message = models.TextField()
    related_object_type = models.CharField(max_length=50, blank=True)  # 'expense', 'settlement', 'electricity_bill'
    related_object_id = models.IntegerField(null=True, blank=True)
    electricity_bill = models.ForeignKey('recurring.ElectricityBill', on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read']),
            models.Index(fields=['user', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.type} - {self.title}"

