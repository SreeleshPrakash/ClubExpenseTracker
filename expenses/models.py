from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from decimal import Decimal

User = get_user_model()


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    icon = models.CharField(max_length=10, default='💰')
    color = models.CharField(max_length=7, default='#673AB7')
    
    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Expense(models.Model):
    SPLIT_TYPES = [
        ('equal', 'Equal'),
        ('percentage', 'Percentage'),
        ('custom', 'Custom'),
    ]
    
    EDIT_STATUS_CHOICES = [
        ('none', 'None'),
        ('requested', 'Edit Requested'),
        ('approved', 'Edit Approved'),
        ('rejected', 'Edit Rejected'),
        ('edited', 'Edited'),
    ]
    
    title = models.CharField(max_length=255)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='expenses_created')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    date = models.DateField()
    split_type = models.CharField(max_length=20, choices=SPLIT_TYPES, default='equal')
    notes = models.TextField(blank=True)
    edit_status = models.CharField(max_length=20, choices=EDIT_STATUS_CHOICES, default='none')
    edit_requested_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='expense_edit_requests')
    edit_requested_at = models.DateTimeField(null=True, blank=True)
    edit_approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='expense_edit_approvals')
    edit_approved_at = models.DateTimeField(null=True, blank=True)
    is_deleted = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date', '-created_at']
    
    def __str__(self):
        return f"{self.title} - ₹{self.total_amount}"


class ExpensePayer(models.Model):
    expense = models.ForeignKey(Expense, on_delete=models.CASCADE, related_name='payers')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='expenses_contributed')
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    
    class Meta:
        unique_together = ['expense', 'user']
    
    def __str__(self):
        return f"{self.user.email} paid ₹{self.amount} for {self.expense.title}"


class ExpenseShare(models.Model):
    expense = models.ForeignKey(Expense, on_delete=models.CASCADE, related_name='shares')
    member = models.ForeignKey(User, on_delete=models.CASCADE, related_name='expense_shares')
    share_amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    class Meta:
        unique_together = ['expense', 'member']
    
    def __str__(self):
        return f"{self.member.email} - ₹{self.share_amount}"


class Settlement(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('rejected', 'Rejected'),
    ]
    
    PAYMENT_MODE_CHOICES = [
        ('cash', 'Cash'),
        ('bank', 'Bank'),
    ]
    
    payer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='settlements_paid')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='settlements_received')
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    date = models.DateField(auto_now_add=True)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_mode = models.CharField(max_length=10, choices=PAYMENT_MODE_CHOICES, default='cash')
    transaction_slip = models.ImageField(upload_to='settlement_slips/', null=True, blank=True)
    confirmed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='settlements_confirmed')
    confirmed_at = models.DateTimeField(null=True, blank=True)
    bulk_group_id = models.UUIDField(null=True, blank=True, db_index=True)  # For grouping bulk settlements
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.payer.email} → {self.receiver.email}: ₹{self.amount} ({self.status})"
