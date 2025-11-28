# 🧭 PROJECT: Club Expense & Member Balance Manager

A mobile-friendly web app (like a mini Splitwise) for your club’s rent, utilities, drinks, food, and shared item expenses — tracking who owes whom, recurring auto-expenses, and member balances.

---

## ✅ PHASE 1 — PROJECT PLANNING & SETUP

### Step 1: Define Project Structure
Create a Django project `club_manager` with apps `accounts` and `expenses`.

### Step 2: Environment & Dependencies
```
python -m venv venv
source venv/bin/activate
pip install django djangorestframework djangorestframework-simplejwt drf-yasg psycopg2-binary python-decouple
django-admin startproject club_manager .
python manage.py startapp accounts
python manage.py startapp expenses
```
Configure REST Framework, JWT, and Swagger.

### Step 3: Base Configurations
Use environment variables (`python-decouple`), setup PostgreSQL.

---

## ✅ PHASE 2 — USER & AUTHENTICATION MODULE (accounts app)

### Step 4: Create User Model
Custom `User` model extending `AbstractBaseUser` with fields: name, email, phone, password, join_date, is_admin.

### Step 5: JWT Authentication
Endpoints:
- `/api/auth/register/`
- `/api/auth/login/`
- `/api/auth/token/refresh/`

### Step 6: Member Management
CRUD APIs for members. Only admin can manage all members.

---

## ✅ PHASE 3 — EXPENSE MANAGEMENT MODULE (expenses app)

### Step 7: Models
- **Expense**: title, category, total_amount, paid_by, date
- **ExpenseShare**: expense, member, share_amount
- **RecurringRule**: type, amount, frequency, next_due_date
- **Settlement**: payer, receiver, amount, date
- **WaterRotation**: month, assigned_members, status
- **Category**: name, description

### Step 8: Expense Creation
Endpoint `/api/expenses/create/` — add, split equally or by percentage/custom amount.

### Step 9: Recurring Expenses
Use Celery or cron for auto creation (rent, electricity, water).

### Step 10: Misc Items (Carrom Powder, etc.)
Add as “Miscellaneous” category.

### Step 11: Settlement Logic
Endpoint `/api/settlements/create/` — record payments and adjust balances.

### Step 12: Balance Summary
Endpoint `/api/balance/summary/` — show debts, credits, simplified settlements.

---

## ✅ PHASE 4 — DASHBOARD & ANALYTICS

### Step 13: Dashboard APIs
Return total expenses, category breakdown, contributions, upcoming recurring expenses.

### Step 14: Reports
Endpoints:
- `/api/reports/monthly/`
- `/api/reports/export/pdf/`
- `/api/reports/export/excel/`

---

## ✅ PHASE 5 — FRONTEND (MOBILE OPTIMIZED)

### Step 15: Frontend Setup
React (Vite) + Tailwind + Axios + React Router + Recharts.

### Step 16: Core Pages
Login, Dashboard, Add Expense, Expense History, Balance, Settlements, Settings, Profile.

### Step 17: UI Design
Mobile-first, max width 480px, bottom nav bar, rounded cards.

### Step 18: API Integration
Axios + JWT + React Query or Redux Toolkit.

---

## ✅ PHASE 6 — DEPLOYMENT

### Step 19: Docker Setup
Dockerize backend, frontend, and PostgreSQL using `docker-compose.yml`.

### Step 20: Hosting
Deploy backend (Render/Railway), frontend (Vercel/Netlify).

### Step 21: Scheduled Tasks
Setup Celery beat/cron for auto expenses and reminders.

---

## ✅ PHASE 7 — FUTURE ENHANCEMENTS

- WhatsApp bot for expense input.
- AI-based expense categorization.
- Monthly WhatsApp/email reports.
- Multi-room support (multi-tenant).

---

## 📋 SUMMARY TABLE

| Phase | Title | Key Deliverables |
|-------|--------|------------------|
| 1 | Setup | Django + Env Config |
| 2 | Auth | JWT Login, Member CRUD |
| 3 | Expenses | Add, Split, Recurring, Settlement |
| 4 | Dashboard | Stats, Reports, Simplified Debts |
| 5 | Frontend | Mobile UI (React + Tailwind) |
| 6 | Deployment | Docker + Hosting |
| 7 | Future | AI/WhatsApp Integrations |
