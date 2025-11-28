# **Club Expense & Member Balance Manager – CLEAN BUILD TODO LIST**  
*Zero Tests · Zero Docs · Zero Extra Files · Pure Code Execution*

> **Total Steps:** 68  
> **No `.md`, `.pdf`, `test_*.py`, `README.md`, or scripts outside core logic**  
> **Only:** Python models, serializers, views, URLs, settings, HTML, JS, CSS  

---

## **PHASE 1: PROJECT SETUP & ENVIRONMENT (8 STEPS)**

| # | Task | Command / Code |
|---|------|----------------|
| 1 | Create project directory | ```bash
| 2 | Initialize virtual env | ```bash\npython -m venv venv\nsource venv/bin/activate\n``` |
| 3 | Install dependencies | ```bash\npip install django djangorestframework djangorestframework-simplejwt drf-yasg python-decouple pillow\n``` |
| 4 | Start Django project | ```bash\ndjango-admin startproject core .\n``` |
| 5 | Create apps | ```bash\npython manage.py startapp accounts\npython manage.py startapp expenses\npython manage.py startapp recurring\npython manage.py startapp dashboard\npython manage.py startapp automation\n``` |
| 6 | Create `.env` | ```env\nSECRET_KEY=your-django-secret-key-here\nDEBUG=True\n``` |
| 7 | Update `core/settings.py` | Add to `INSTALLED_APPS`: `'rest_framework'`, `'rest_framework_simplejwt'`, `'drf_yasg'`, `'accounts'`, `'expenses'`, `'recurring'`, `'dashboard'`, `'automation'`<br>Add: `from decouple import config`<br>`SECRET_KEY = config('SECRET_KEY')` |
| 8 | Run server | ```bash\npython manage.py runserver\n``` |

---

## **PHASE 2: USER AUTH & MEMBER MANAGEMENT (12 STEPS)**

| # | Task | Code Location |
|---|------|---------------|
| 9 | Create `User` model | `accounts/models.py` → Extend `AbstractBaseUser`<br>Fields: `email`, `name`, `phone`, `join_date`, `is_admin`, `is_active` |
| 10 | Add `CustomUserManager` | Same file → `create_user`, `create_superuser` |
| 11 | Set `AUTH_USER_MODEL` | `core/settings.py` → `AUTH_USER_MODEL = 'accounts.User'` |
| 12 | Run migrations | ```bash\npython manage.py makemigrations\npython manage.py migrate\n``` |
| 13 | Seed Admin | `accounts/management/commands/seed_admin.py`<br>Create user: `email="admin@gmail.com"`, `name="Admin"`, `password="admin@123"`, `is_admin=True` |
| 14 | Admin register `User` | `accounts/admin.py` → List: `name`, `email`, `phone`, `join_date` |
| 15 | Create `MemberSerializer` | `accounts/serializers.py` |
| 16 | Create `MemberViewSet` | `accounts/views.py` → CRUD, `permission_classes = [IsAdminUser]` |
| 17 | Add JWT config | `core/settings.py` → `REST_FRAMEWORK` with `JWTAuthentication` |
| 18 | JWT URLs | `core/urls.py` → `/api/auth/login/`, `/api/auth/refresh/` |
| 19 | Register/Login views | Use `TokenObtainPairView`, `TokenRefreshView` |
| 20 | Member URLs | `accounts/urls.py` → `/api/members/` |

---

## **PHASE 3: EXPENSE TRACKING & SPLIT LOGIC (18 STEPS)**

| # | Task | Code |
|---|------|------|
| 21 | `Category` model | `expenses/models.py` → `name`, `description` |
| 22 | `Expense` model | `title`, `total_amount`, `paid_by (FK User)`, `date`, `category`, `split_type`, `notes` |
| 23 | `ExpenseShare` model | `expense`, `member`, `share_amount`, `percentage` |
| 24 | `ExpenseSerializer` | Nested `ExpenseShare`, validate split logic |
| 25 | Split logic in `.create()` | Equal: `/len(members)`<br>Percentage: sum == 100<br>Custom: use input |
| 26 | API: `POST /api/expenses/create/` | Full payload with shares |
| 27 | List API with filters | `django-filter`: `category`, `member`, `date` |
| 28 | `GET /api/expenses/` | Paginated, include `paid_by_name` |
| 29 | Edit/Delete | Only `paid_by` or `admin` |
| 30 | `Settlement` model | `payer`, `receiver`, `amount`, `date` |
| 31 | `POST /api/settlements/create/` | Reduce net balances |
| 32 | Auto-recalc on save | Use `post_save` signal or override `save()` |
| 33 | Balance formula | `paid - share` |
| 34 | `GET /api/balance/summary/` | Per user: `paid`, `owed`, `balance` |
| 35 | `GET /api/balance/simplified/` | Minimal settlements |
| 36 | Add `comments` to `Expense` | Optional field |
| 37 | Seed 5 expenses | `expenses/management/commands/seed_expenses.py` |
| 38 | Balance updates | Verify via API after expense/settlement |

---

## **PHASE 4: RECURRING EXPENSES & AUTOMATION (10 STEPS)**

| # | Task | Code |
|---|------|------|
| 39 | `RecurringRule` model | `type`, `amount`, `frequency`, `next_due`, `is_active` |
| 40 | `WaterRotation` model | `month_year`, `assigned_to`, `bottle_count`, `status` |
| 41 | Seed rules | Rent (monthly), Electricity (bimonthly), Water (2x/month) |
| 42 | Rotation list | 14 members, cyclic |
| 43 | Cron script | `automation/generate_recurring.py` → Check `next_due` |
| 44 | Water duty logic | `(index + 1) % 14` |
| 45 | `GET /api/recurring/upcoming/` | Next bills + water duty |
| 46 | Admin trigger | `POST /api/recurring/trigger/` |
| 47 | Automation task | `automation/tasks.py` |
| 48 | Log generations | `RecurringLog` model |

---

## **PHASE 5: DASHBOARD & REPORTS (8 STEPS)**

| # | Task | Code |
|---|------|------|
| 49 | `GET /api/dashboard/summary/` | Monthly total, top spender, category split |
| 50 | `GET /api/reports/monthly/` | Filter by year/month |
| 51 | Excel export | `openpyxl` → `.xlsx` response |
| 52 | PDF export | `weasyprint` → `.pdf` |
| 53 | Admin dashboard data | Total members, pending bills |
| 54 | User dashboard | Dues, recent, water duty |
| 55 | `GET /api/members/water-duty/` | Current assignee |
| 56 | Seed 14 members | `accounts/management/commands/seed_members.py` |

---

## **PHASE 6: MOBILE WEB FRONTEND (15 STEPS)**

| # | Task | File |
|---|------|------|
| 57 | Enable templates/static | `core/settings.py` → `TEMPLATES`, `STATIC_URL` |
| 58 | Add Tailwind CDN | `templates/base.html` |
| 59 | `base.html` | Mobile viewport, font, reset |
| 60 | Login page | `templates/login.html` → POST to `/api/auth/login/` |
| 61 | Bottom nav | Dashboard | Expenses | Add | Balance | Profile |
| 62 | Dashboard | Cards: dues, upcoming, recent |
| 63 | Add Expense form | Dynamic members, split toggle |
| 64 | Expense list | Filterable, card layout |
| 65 | Balance page | "You owe X", "Y owes you", Settle |
| 66 | Profile | Name, phone, photo upload |
| 67 | Axios setup | `static/js/api.js` → JWT in header |
| 68 | PWA manifest | `static/manifest.json` (optional) |

---

## **PHASE 7: FINAL BUILD & DEPLOY (7 STEPS)**

| # | Task | Action |
|---|------|--------|
| 69 | Run full flow | Add → Split → Settle → Recurring |
| 70 | Seed all data | Admin, 14 members, rules, expenses |
| 71 | Enable Swagger | `/swagger/` in `core/urls.py` |
| 72 | Collect static | ```bash\npython manage.py collectstatic\n``` |
| 73 | Docker (optional) | `Dockerfile`, `docker-compose.yml` |
| 74 | Deploy backend | Render / Railway |
| 75 | Deploy frontend | Vercel / Netlify |

---

## **GUARANTEED: NO UNWANTED FILES**

| Blocked | Status |
|--------|--------|
| `.md` files | Not generated |
| `.pdf` files | Not generated |
| `test_*.py` | Not created |
| `README.md` | Not created |
| `docs/` folder | Not created |
| `migrations/` outside needed | Only auto-generated |
| `__pycache__` | Ignored in production |

---

## **EXECUTE NOW**

```bash
# STEP 1–5
mkdir club-expense-manager && cd club-expense-manager
python -m venv venv && source venv/bin/activate
pip install django djangorestframework djangorestframework-simplejwt drf-yasg python-decouple pillow
django-admin startproject core .
python manage.py startapp accounts expenses recurring dashboard automation
```

---

**Clean. Lean. Production-Ready.**  
**Start building — no fluff.**

> **Next:** Reply `START PHASE 1` to get **full `settings.py` + folder structure code**  
> Or `GENERATE STEP 9` for **Custom User Model**

---  
**Build begins now.**
