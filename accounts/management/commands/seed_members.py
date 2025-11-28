from django.core.management.base import BaseCommand
from accounts.models import User


class Command(BaseCommand):
    help = 'Seed 14 sample members'
    
    def handle(self, *args, **options):
        members_data = [
            {'email': 'member1@example.com', 'name': 'John Doe', 'phone': '+91 98765 43210'},
            {'email': 'member2@example.com', 'name': 'Jane Smith', 'phone': '+91 98765 43211'},
            {'email': 'member3@example.com', 'name': 'Bob Johnson', 'phone': '+91 98765 43212'},
            {'email': 'member4@example.com', 'name': 'Alice Williams', 'phone': '+91 98765 43213'},
            {'email': 'member5@example.com', 'name': 'Charlie Brown', 'phone': '+91 98765 43214'},
            {'email': 'member6@example.com', 'name': 'Diana Prince', 'phone': '+91 98765 43215'},
            {'email': 'member7@example.com', 'name': 'Eve Adams', 'phone': '+91 98765 43216'},
            {'email': 'member8@example.com', 'name': 'Frank Miller', 'phone': '+91 98765 43217'},
            {'email': 'member9@example.com', 'name': 'Grace Lee', 'phone': '+91 98765 43218'},
            {'email': 'member10@example.com', 'name': 'Henry Wilson', 'phone': '+91 98765 43219'},
            {'email': 'member11@example.com', 'name': 'Ivy Chen', 'phone': '+91 98765 43220'},
            {'email': 'member12@example.com', 'name': 'Jack Taylor', 'phone': '+91 98765 43221'},
            {'email': 'member13@example.com', 'name': 'Kate Martinez', 'phone': '+91 98765 43222'},
            {'email': 'member14@example.com', 'name': 'Leo Anderson', 'phone': '+91 98765 43223'},
        ]
        
        for member_data in members_data:
            if not User.objects.filter(email=member_data['email']).exists():
                User.objects.create_user(
                    email=member_data['email'],
                    password='member@123',
                    name=member_data['name'],
                    phone=member_data['phone']
                )
                self.stdout.write(self.style.SUCCESS(f'Created member: {member_data["email"]}'))
            else:
                self.stdout.write(self.style.WARNING(f'Member already exists: {member_data["email"]}'))
        
        self.stdout.write(self.style.SUCCESS('Successfully seeded members'))

