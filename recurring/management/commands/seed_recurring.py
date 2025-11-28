from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from recurring.models import RecurringRule, WaterRotation
from datetime import date, timedelta

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed recurring rules'
    
    def handle(self, *args, **options):
        users = list(User.objects.filter(is_active=True))
        if not users:
            self.stdout.write(self.style.WARNING('No active users found'))
            return
        
        # Create Rent rule (monthly)
        rent_rule, _ = RecurringRule.objects.get_or_create(
            title='Rent',
            defaults={
                'type': 'rent',
                'amount': 8000.00,
                'frequency': 'monthly',
                'next_due_date': date.today() + timedelta(days=5),
                'split_equal': True,
                'is_active': True
            }
        )
        
        # Note: Electricity bills are now handled separately via electricity bill management
        # They are not part of recurring rules anymore
        
        # Create Water rule (rotation, 2x per month)
        water_rule, _ = RecurringRule.objects.get_or_create(
            title='Water Refill',
            defaults={
                'type': 'water',
                'amount': 150.00,
                'frequency': 'biweekly',
                'next_due_date': date.today() + timedelta(days=7),
                'split_equal': True,
                'is_active': True
            }
        )
        
        # Create water rotation list (14 members rotation)
        if len(users) >= 14:
            rotation_users = users[:14]
        else:
            rotation_users = users * (14 // len(users) + 1)
            rotation_users = rotation_users[:14]
        
        for idx, user in enumerate(rotation_users):
            WaterRotation.objects.get_or_create(
                rule=water_rule,
                assigned_member=user,
                defaults={
                    'due_date': date.today() + timedelta(days=7 * (idx + 1)),
                    'status': 'pending'
                }
            )
        
        self.stdout.write(self.style.SUCCESS('Successfully seeded recurring rules'))

