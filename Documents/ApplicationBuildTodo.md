# **ApplicationBuildTodo.md**  
# **ClubTrack – Full-Stack Django MVT Build (Backend + Mobile-First Templates + API Integration)**  

> **Goal:** Zero-test, zero-doc, pure-code execution – a **mobile-only** responsive web app (max-width 480 px) that mirrors the UI/UX in the provided screenshots and `ClubTrack-DesignUIUX.md`.  
> **Architecture:** Django MVT + DRF + JWT + Tailwind CDN + Axios (no separate React/Vite).  
> **Database:** SQLite (dev) – ready for PostgreSQL later.  
> **Total Steps:** **112**  

---

## **PHASE 0 – PROJECT INITIALIZATION (6 STEPS)**

| # | Task | Command / File |
|---|------|----------------|
| 0.1 | Create folder & venv | `mkdir clubtrack && cd clubtrack`<br>`python -m venv venv && source venv/bin/activate` |
| 0.2 | Install core packages | `pip install django djangorestframework djangorestframework-simplejwt drf-yasg python-decouple pillow django-cors-headers django-filter openpyxl weasyprint` |
| 0.3 | Start Django project | `django-admin startproject core .` |
| 0.4 | Create apps | `python manage.py startapp accounts`<br>`python manage.py startapp expenses`<br>`python manage.py startapp recurring`<br>`python manage.py startapp dashboard`<br>`python manage.py startapp automation` |
| 0.5 | Create `.env` | ```env<br>SECRET_KEY=change-me<br>DEBUG=True<br>DB_NAME=db.sqlite3<br>CORS_ORIGINS=http://localhost:8000,http://127.0.0.1:8000<br>``` |
| 0.6 | `core/settings.py` – **full config** | ```python<br>from decouple import config, Csv<br>SECRET_KEY = config('SECRET_KEY')<br>DEBUG = config('DEBUG', cast=bool)<br>ALLOWED_HOSTS = ['*']<br>INSTALLED_APPS += ['corsheaders','rest_framework','rest_framework_simplejwt','drf_yasg','django_filters','accounts','expenses','recurring','dashboard','automation']<br>MIDDLEWARE = ['corsheaders.middleware.CorsMiddleware', ...]<br>CORS_ALLOWED_ORIGINS = config('CORS_ORIGINS', cast=Csv())<br>REST_FRAMEWORK = { 'DEFAULT_AUTHENTICATION_CLASSES': ('rest_framework_simplejwt.authentication.JWTAuthentication',), 'DEFAULT_FILTER_BACKENDS': ['django_filters.rest_framework.DjangoFilterBackend'] }<br>DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3','NAME': BASE_DIR / config('DB_NAME')}}<br>STATIC_URL = '/static/'<br>STATIC_ROOT = BASE_DIR / 'staticfiles'<br>TEMPLATES[0]['DIRS'] = [BASE_DIR / 'templates']<br>``` |

---

## **PHASE 1 – USER & AUTHENTICATION (12 STEPS)**

| # | Task | File / Code |
|---|------|-------------|
| 1.1 | Custom `User` model | `accounts/models.py` → `email = models.EmailField(unique=True)`, `is_admin`, `phone`, `avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)` |
| 1.2 | `CustomUserManager` (email required) | same file |
| 1.3 | `AUTH_USER_MODEL = 'accounts.User'` | `core/settings.py` |
| 1.4 | Admin registration | `accounts/admin.py` → `admin.site.register(User)` |
| 1.5 | `UserSerializer` (read-only `balance`) | `accounts/serializers.py` |
| 1.6 | `MemberViewSet` – **Admin only** | `accounts/views.py` → `permission_classes = [IsAdminUser]` |
| 1.7 | JWT URLs | `core/urls.py` → `path('api/v1/auth/', include('rest_framework_simplejwt.urls'))` |
| 1.8 | Login template | `templates/auth/login.html` – **exact copy** of screenshot (Tailwind CDN) |
| 1.9 | Register template (admin-only) | `templates/auth/register.html` |
| 1.10 | Profile template | `templates/profile.html` – avatar upload, name, phone, net balance |
| 1.11 | `axios` helper | `static/js/api.js` → `const token = localStorage.getItem('access'); axios.defaults.headers.common['Authorization'] = 'Bearer '+token;` |
| 1.12 | Seed admin | `seed_admin.py` → `admin@gmail.com / admin@123 / is_admin=True` |

---

## **PHASE 2 – EXPENSE MODELS & SPLIT LOGIC (18 STEPS)**

| # | Task | File |
|---|------|------|
| 2.1 | `Category` model | `expenses/models.py` |
| 2.2 | `Expense` model (`title`, `total_amount`, `paid_by`, `category`, `date`, `split_type`, `notes`) |
| 2.3 | `ExpenseShare` model (`expense`, `member`, `share_amount`, `percentage`) |
| 2.4 | `Settlement` model (`payer`, `receiver`, `amount`, `date`) |
| 2.5 | `ExpenseSerializer` – **nested `ExpenseShare`** |
| 2.6 | `validate()` – **percentage sum == 100** |
| 2.7 | Equal split logic (`total / selected_count`) |
| 2.8 | `ExpenseViewSet` – `create()` handles nested shares |
| 2.9 | `list()` with `django-filter` (`category`, `date_from`, `date_to`, `member`) |
| 2.10 | Permissions: `paid_by` **or** `admin` can edit/delete |
| 2.11 | Signal `post_save` / `post_delete` → recalc balances |
| 2.12 | Balance calculation stored in `User.balance` (cached) |
| 2.13 | `BalanceSummaryAPIView` → `{total_spend, pending_dues, credit, simplified_debts[]}` |
| 2.14 | `SettlementCreateAPIView` → adjust balances |
| 2.15 | URLs under `/api/v1/expenses/`, `/api/v1/settlements/`, `/api/v1/balance/` |
| 2.16 | Seed 5 sample expenses (Food, Drinks, Electricity, etc.) |
| 2.17 | Error handling → `400` JSON with `detail` |
| 2.18 | `Expense` list template | `templates/expenses/list.html` – card rows, icons, hover |

---

## **PHASE 3 – RECURRING EXPENSES & ROTATION (14 STEPS)**

| # | Task | File |
|---|------|------|
| 3.1 | `RecurringRule` (`type`, `amount`, `frequency`, `next_due_date`, `split_equal`) |
| 3.2 | `WaterRotation` (`rule`, `assigned_member`, `status`) |
| 3.3 | Seed **Rent** (monthly, equal), **Electricity** (bi-monthly), **Water** (2×/month, rotation) |
| 3.4 | Rotation logic: `(idx + 1) % total_members` |
| 3.5 | `generate_recurring_expenses()` – **try/except**, log to `RecurringLog` |
| 3.6 | `RecurringRuleViewSet` – admin CRUD |
| 3.7 | `TriggerRecurringAPIView` – admin only, calls generator |
| 3.8 | `UpcomingRecurringAPIView` – next 3 items |
| 3.9 | URLs `/api/v1/recurring/rules/`, `/api/v1/recurring/upcoming/`, `/api/v1/recurring/trigger/` |
| 3.10 | Dashboard widget template | `templates/dashboard/upcoming.html` – countdown, icons |
| 3.11 | Water duty API `/api/v1/members/water-duty/` |
| 3.12 | Seed rotation list (14 members) |
| 3.13 | `RecurringLog` model for audit |
| 3.14 | Cron placeholder comment in `automation/tasks.py` |

---

## **PHASE 4 – DASHBOARD & REPORTS (10 STEPS)**

| # | Task | File |
|---|------|------|
| 4.1 | `DashboardSummaryAPIView` – KPI JSON (total_spend, pending, credit, recent 3 expenses) |
| 4.2 | `MonthlyReportAPIView` – filter by year/month |
| 4.3 | Excel export (`openpyxl`) `/api/v1/reports/excel/` |
| 4.4 | PDF export (`weasyprint`) `/api/v1/reports/pdf/` |
| 4.5 | Admin stats endpoint `/api/v1/admin/stats/` |
| 4.6 | Dashboard template | `templates/dashboard/home.html` – **exact KPI cards** from screenshot, glassmorphic |
| 4.7 | Recent expenses card template |
| 4.8 | Upcoming recurring card template |
| 4.9 | Profile card (bottom) |
| 4.10 | Bottom navigation component (`templates/partials/bottom_nav.html`) – 5 icons, active state |

---

## **PHASE 5 – MOBILE-FIRST TEMPLATES & COMMON STYLES (20 STEPS)**

> **All templates extend `base.html` with Tailwind CDN + custom CSS matching `ClubTrack-DesignUIUX.md`**

| # | Template | Key Elements |
|---|----------|--------------|
| 5.1 | `templates/base.html` | `<meta viewport>`, Tailwind CDN, Inter font, global CSS variables (primary `#673AB7`, accent `#3F51B5`, glassmorphism) |
| 5.2 | `templates/partials/header.html` | Purple header, title, optional back button |
| 5.3 | `templates/partials/bottom_nav.html` | 5 icons (home, payments, add_circle, wallet, person), active purple |
| 5.4 | `templates/auth/login.html` | **Exact screenshot** – centered card, email/password, “Login” purple button |
| 5.5 | `templates/auth/register.html` | Admin-only form |
| 5.6 | `templates/dashboard/home.html` | KPI row, Recent Expenses list, Upcoming Recurring, Profile card |
| 5.7 | `templates/expenses/list.html` | Scrollable list, category icons, amount right-aligned |
| 5.8 | `templates/expenses/add.html` | Modal-style full-screen form, split type tabs (Equal / % / Custom), member checkboxes |
| 5.9 | `templates/expenses/detail.html` | Expandable card, comments, edit/delete buttons |
| 5.10 | `templates/balance/summary.html` | “You Owe” red, “You Are Owed” green, simplified debts list, Settle button |
| 5.11 | `templates/balance/settle.html` | Select payer/receiver, amount, confirm |
| 5.12 | `templates/profile.html` | Avatar upload, name, phone, net balance, edit button |
| 5.13 | `templates/reports/monthly.html` | Date picker, table, Export buttons |
| 5.14 | `templates/admin/members.html` | Table, Add Member FAB |
| 5.15 | `templates/admin/recurring.html` | List rules, edit next-due, rotation list |
| 5.16 | `static/css/custom.css` | Glassmorphism, ripple, FAB pulse, hover lift |
| 5.17 | `static/js/main.js` | Bottom nav active class, FAB open Add Expense modal |
| 5.18 | `static/js/api.js` | Axios instance, token refresh interceptor, toast helper |
| 5.19 | `static/js/expense_form.js` | Dynamic share calculation, % validation |
| 5.20 | PWA manifest (optional) | `static/manifest.json` |

---

## **PHASE 6 – API ROUTING & SWAGGER (6 STEPS)**

| # | Task | Code |
|---|------|------|
| 6.1 | `core/urls.py` – versioned prefix | `path('api/v1/', include('api.urls'))` |
| 6.2 | `api/urls.py` – include each app router |
| 6.3 | Swagger setup | `path('swagger/', schema_view.with_ui('swagger'))` |
| 6.4 | Redoc UI | `path('redoc/', schema_view.with_ui('redoc'))` |
| 6.5 | CORS whitelist from `.env` |
| 6.6 | `router.register(r'members', MemberViewSet)` etc. |

---

## **PHASE 7 – SEED DATA & FINAL TESTING (8 STEPS)**

| # | Task | Command |
|---|------|---------|
| 7.1 | `python manage.py makemigrations && python manage.py migrate` |
| 7.2 | Run seed scripts: admin → 14 members → recurring rules → sample expenses |
| 7.3 | `python manage.py runserver` |
| 7.4 | Test login → dashboard → add expense → split → settle |
| 7.5 | Verify recurring trigger (manual POST) |
| 7.6 | Export PDF/Excel |
| 7.7 | Check mobile view (Chrome DevTools ≤480 px) |
| 7.8 | `python manage.py collectstatic` |

---

## **PHASE 8 – DEPLOYMENT READY (6 STEPS)**

| # | Task |
|---|------|
| 8.1 | `Dockerfile` (multi-stage) |
| 8.2 | `docker-compose.yml` (django + sqlite volume) |
| 8.3 | `gunicorn` + `whitenoise` for static |
| 8.4 | Environment variables on Render/Railway |
| 8.5 | HTTPS enforced |
| 8.6 | Health check `/api/v1/health/` |

---

## **DELIVERABLE SUMMARY**

| Artifact | Location |
|----------|----------|
| **Backend API** | `api/v1/*` (Swagger) |
| **Templates** | `templates/` (mobile-first) |
| **Static** | `static/` (Tailwind, custom CSS, JS) |
| **Database** | `db.sqlite3` (seed data) |
| **Docker** | root `Dockerfile` + `docker-compose.yml` |

---

**Execute PHASE 0 now**

```bash
mkdir clubtrack && cd clubtrack
python -m venv venv && source venv/bin/activate
pip install django djangorestframework djangorestframework-simplejwt drf-yasg python-decouple pillow django-cors-headers django-filter openpyxl weasyprint
django-admin startproject core .
python manage.py startapp accounts expenses recurring dashboard automation
