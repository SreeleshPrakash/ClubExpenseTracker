from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from decimal import Decimal
from .models import Expense, ExpenseShare, ExpensePayer, Settlement

User = get_user_model()


def recalculate_balances():
    """Recalculate all user balances based on expenses and settlements"""
    users = User.objects.all()
    
    for user in users:
        balance = Decimal('0.00')
        
        # Add expenses paid by user (using ExpensePayer)
        expenses_contributed = ExpensePayer.objects.filter(user=user)
        for payer in expenses_contributed:
            balance += payer.amount
        
        # Subtract user's shares in expenses
        user_shares = ExpenseShare.objects.filter(member=user)
        for share in user_shares:
            balance -= share.share_amount
        
        # Add settlements received (only confirmed)
        settlements_received = Settlement.objects.filter(receiver=user, status='confirmed')
        for settlement in settlements_received:
            balance += settlement.amount
        
        # Subtract settlements paid (only confirmed)
        settlements_paid = Settlement.objects.filter(payer=user, status='confirmed')
        for settlement in settlements_paid:
            balance -= settlement.amount
        
        user.balance = balance
        user.save(update_fields=['balance'])


@receiver(post_save, sender=Expense)
@receiver(post_delete, sender=Expense)
@receiver(post_save, sender=ExpenseShare)
@receiver(post_delete, sender=ExpenseShare)
@receiver(post_save, sender=ExpensePayer)
@receiver(post_delete, sender=ExpensePayer)
@receiver(post_save, sender=Settlement)
@receiver(post_delete, sender=Settlement)
def update_balances(sender, instance, **kwargs):
    """Update balances when expenses, shares, payers, or settlements change"""
    recalculate_balances()

