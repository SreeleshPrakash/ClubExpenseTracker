#!/usr/bin/env python
"""
Seed script to create admin user
Run: python manage.py shell < seed_admin.py
Or: python manage.py shell
Then copy-paste the code below
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from accounts.models import User

# Create admin user
admin_email = 'admin@gmail.com'
admin_password = 'admin@123'

if not User.objects.filter(email=admin_email).exists():
    admin_user = User.objects.create_superuser(
        email=admin_email,
        password=admin_password,
        name='Admin User',
        is_admin=True
    )
    print(f'Admin user created: {admin_email}')
else:
    print(f'Admin user already exists: {admin_email}')

