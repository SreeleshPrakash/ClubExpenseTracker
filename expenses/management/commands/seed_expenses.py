from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from expenses.models import Category, Expense, ExpenseShare
from decimal import Decimal
from datetime import date, timedelta

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed sample expenses'
    
    def handle(self, *args, **options):
        # Create categories
        categories = {
            'Food': {'icon': '🍕', 'color': '#FF9800'},
            'Drinks': {'icon': '🍺', 'color': '#2196F3'},
            'Electricity': {'icon': '💡', 'color': '#FFC107'},
            'Water': {'icon': '💧', 'color': '#00BCD4'},
            'Rent': {'icon': '🏠', 'color': '#673AB7'},
            'Miscellaneous': {'icon': '💰', 'color': '#9E9E9E'},
        }
        
        for name, data in categories.items():
            Category.objects.get_or_create(
                name=name,
                defaults=data
            )
        
        # Get users
        users = list(User.objects.all())
        if len(users) < 2:
            self.stdout.write(self.style.WARNING('Need at least 2 users to create expenses'))
            return
        
        # Create sample expenses
        food_cat = Category.objects.get(name='Food')
        drinks_cat = Category.objects.get(name='Drinks')
        electricity_cat = Category.objects.get(name='Electricity')
        
        expenses_data = [
            {
                'title': 'Pizza Night',
                'total_amount': Decimal('400.00'),
                'category': food_cat,
                'paid_by': users[0],
                'members': users[:3],
            },
            {
                'title': 'Beer Party',
                'total_amount': Decimal('750.00'),
                'category': drinks_cat,
                'paid_by': users[1],
                'members': users[:4],
            },
            {
                'title': 'Electricity Bill',
                'total_amount': Decimal('200.00'),
                'category': electricity_cat,
                'paid_by': users[0],
                'members': users[:2],
            },
        ]
        
        for idx, exp_data in enumerate(expenses_data):
            expense = Expense.objects.create(
                title=exp_data['title'],
                total_amount=exp_data['total_amount'],
                paid_by=exp_data['paid_by'],
                category=exp_data['category'],
                date=date.today() - timedelta(days=idx),
                split_type='equal',
            )
            
            # Create equal shares
            share_amount = exp_data['total_amount'] / len(exp_data['members'])
            for member in exp_data['members']:
                ExpenseShare.objects.create(
                    expense=expense,
                    member=member,
                    share_amount=share_amount
                )
        
        self.stdout.write(self.style.SUCCESS('Successfully seeded expenses'))

