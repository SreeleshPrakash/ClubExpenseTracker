# ClubTrack - Expense Management System

**Current Stable Version: V1.0.0**

A modern, mobile-first shared expense & member balance manager built with Django.

## Features

- **User Authentication**: JWT-based authentication with role-based access
- **Expense Management**: Add expenses with equal, percentage, or custom splits
- **Recurring Expenses**: Automate recurring bills (rent, electricity, water) with rotation logic
- **Balance Tracking**: Real-time balance calculation and simplified debt tracking
- **Settlements**: Record settlements between members
- **Reports**: Export monthly reports in PDF and Excel formats
- **Mobile-First Design**: Responsive UI optimized for mobile devices (max-width 480px)

## Tech Stack

- **Backend**: Django 4.2+ with Django REST Framework
- **Authentication**: JWT (djangorestframework-simplejwt)
- **Database**: SQLite (dev) / PostgreSQL (production)
- **Frontend**: Django Templates with Tailwind CSS CDN
- **API Documentation**: Swagger/OpenAPI (drf-yasg)

## Installation

1. **Clone the repository**
   ```bash
   cd ClubExpenseSplit
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create .env file** (optional, defaults are set)
   ```env
   SECRET_KEY=your-secret-key-here
   DEBUG=True
   DB_NAME=db.sqlite3
   CORS_ORIGINS=http://localhost:8000,http://127.0.0.1:8000
   ```

5. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create admin user**
   ```bash
   python manage.py shell
   ```
   ```python
   from accounts.models import User
   User.objects.create_superuser(email='admin@gmail.com', password='admin@123', name='Admin', is_admin=True)
   ```

7. **Seed sample data** (optional)
   ```bash
   python manage.py seed_members
   python manage.py seed_expenses
   python manage.py seed_recurring
   ```

8. **Run development server**
   ```bash
   python manage.py runserver
   ```

9. **Access the application**
   - Web UI: http://localhost:8000
   - Admin Panel: http://localhost:8000/admin/
   - API Docs: http://localhost:8000/swagger/

## Default Credentials

- **Email**: admin@gmail.com
- **Password**: admin@123

## API Endpoints

- Authentication: `/api/v1/auth/login/`, `/api/v1/auth/refresh/`
- Members: `/api/v1/members/`
- Expenses: `/api/v1/expenses/expenses/`
- Categories: `/api/v1/expenses/categories/`
- Settlements: `/api/v1/expenses/settlements/`
- Balance: `/api/v1/expenses/balance/summary/`
- Recurring: `/api/v1/recurring/rules/`, `/api/v1/recurring/upcoming/`
- Dashboard: `/api/v1/dashboard/summary/`
- Reports: `/api/v1/dashboard/reports/monthly/`, `/api/v1/dashboard/reports/excel/`, `/api/v1/dashboard/reports/pdf/`

## Docker Deployment

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

2. **Or build Docker image manually**
   ```bash
   docker build -t clubtrack .
   docker run -p 8000:8000 clubtrack
   ```

## Production Deployment

1. Set `DEBUG=False` in environment variables
2. Set a strong `SECRET_KEY`
3. Configure PostgreSQL database
4. Set up static file serving (WhiteNoise or CDN)
5. Configure HTTPS
6. Set up cron jobs for recurring expense generation

## Project Structure

```
ClubExpenseSplit/
├── accounts/          # User authentication & management
├── expenses/          # Expense models, views, serializers
├── recurring/         # Recurring expenses & rotation
├── dashboard/         # Dashboard views & reports
├── automation/        # Scheduled tasks
├── core/              # Django project settings
├── templates/         # HTML templates
├── static/            # CSS, JS, images
└── media/             # User uploads (avatars)
```

## Version Management

### Current Version
- **Stable Release**: V1.0.0 (Frozen codebase)

### Reverting to V1.0.0

If you need to revert to the stable V1.0.0 release, use one of the following methods:

#### Method 1: Checkout the tag (Recommended)
```bash
git checkout v1.0.0
```

#### Method 2: Create a new branch from V1.0.0
```bash
git checkout -b revert-to-v1.0.0 v1.0.0
```

#### Method 3: Reset current branch to V1.0.0 (⚠️ Destructive - use with caution)
```bash
git reset --hard v1.0.0
```

#### Method 4: View V1.0.0 without changing files
```bash
git show v1.0.0
```

### Checking Current Version
```bash
# View the VERSION file
cat VERSION

# List all tags
git tag -l

# View tag details
git show v1.0.0
```

## License

MIT License

