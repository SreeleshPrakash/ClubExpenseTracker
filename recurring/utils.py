from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import date
from decimal import Decimal
from .models import RecurringRule, RecurringLog, WaterRotation, RecurringPaymentMember
from expenses.models import Category, Expense, ExpenseShare

User = get_user_model()


def generate_recurring_expenses():
    """Generate expenses for recurring rules that are due"""
    today = date.today()
    due_rules = RecurringRule.objects.filter(
        is_active=True,
        next_due_date__lte=today
    ).exclude(type='electricity')  # Exclude electricity - handled separately
    
    results = {
        'generated': 0,
        'errors': []
    }
    
    for rule in due_rules:
        try:
            # Check if rule has ended
            if rule.end_date and rule.end_date < today:
                rule.is_active = False
                rule.save()
                continue
            
            # Get or create category
            category_name = rule.title
            category, _ = Category.objects.get_or_create(
                name=category_name,
                defaults={'icon': '💰', 'color': '#673AB7'}
            )
            
            # Get all active members
            members = list(User.objects.filter(is_active=True))
            if not members:
                raise ValueError('No active members found')
            
            # Determine who pays based on payment_type
            payer = members[0]  # Default
            
            if rule.payment_type == 'fixed_person':
                # Get fixed payment members
                fixed_members = RecurringPaymentMember.objects.filter(rule=rule).select_related('member')
                fixed_member_list = [fm.member for fm in fixed_members if fm.member.is_active]
                
                if fixed_member_list:
                    # Use first fixed member as payer (or could rotate among them)
                    payer = fixed_member_list[0]
                else:
                    # Fallback to first active member
                    payer = members[0]
            
            elif rule.payment_type == 'rotate_members':
                # Rotate among all active members
                # Get last payer from logs
                last_log = RecurringLog.objects.filter(
                    rule=rule,
                    success=True,
                    expense__isnull=False
                ).order_by('-generated_at').first()
                
                if last_log and last_log.expense:
                    last_payer = last_log.expense.paid_by
                    try:
                        last_idx = members.index(last_payer)
                        # Rotate by rotation_member_count or 1
                        rotate_count = rule.rotation_member_count or 1
                        next_idx = (last_idx + rotate_count) % len(members)
                        payer = members[next_idx]
                    except ValueError:
                        payer = members[0]
                else:
                    payer = members[0]
            
            # For water type, also use rotation (legacy support)
            if rule.type == 'water':
                # Get next member in rotation
                last_rotation = WaterRotation.objects.filter(
                    rule=rule,
                    status='completed'
                ).order_by('-due_date').first()
                
                if last_rotation:
                    try:
                        last_idx = members.index(last_rotation.assigned_member)
                        next_idx = (last_idx + 1) % len(members)
                        payer = members[next_idx]
                    except ValueError:
                        payer = members[0]
                else:
                    payer = members[0] if not payer else payer
                
                # Create water rotation entry
                WaterRotation.objects.create(
                    rule=rule,
                    assigned_member=payer,
                    due_date=rule.next_due_date,
                    status='pending'
                )
            
            # Create expense
            expense = Expense.objects.create(
                title=rule.title,
                total_amount=rule.amount,
                paid_by=payer,
                category=category,
                date=rule.next_due_date,
                split_type='equal' if rule.split_equal else 'custom',
                notes=f'Auto-generated from recurring rule: {rule.title}'
            )
            
            # Create shares
            if rule.split_equal:
                share_amount = rule.amount / len(members)
                for member in members:
                    ExpenseShare.objects.create(
                        expense=expense,
                        member=member,
                        share_amount=share_amount
                    )
            
            # Update next due date
            rule.next_due_date = rule.calculate_next_due()
            
            # Check if rule should be deactivated (end_date reached)
            if rule.end_date and rule.next_due_date > rule.end_date:
                rule.is_active = False
            
            rule.save()
            
            # Log success
            RecurringLog.objects.create(
                rule=rule,
                expense=expense,
                success=True
            )
            
            results['generated'] += 1
            
        except Exception as e:
            # Log error
            RecurringLog.objects.create(
                rule=rule,
                success=False,
                error_message=str(e)
            )
            results['errors'].append({
                'rule': rule.title,
                'error': str(e)
            })
    
    return results

