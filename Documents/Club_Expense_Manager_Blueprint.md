
# Club Expense Manager - System Blueprint

## Architecture Overview
```
Frontend (Mobile Web - HTML + Tailwind + JS)
          |
          v
Backend (Django REST Framework + SQLite)
          |
          v
Swagger / JWT / Admin Panel
```

## Core Apps & Components
1. **core/** — Common utilities, base models.
2. **users/** — Authentication, profile, roles.
3. **expenses/** — Expense tracking & splitting logic.
4. **recurring/** — Rent, electricity, water refill logic.
5. **dashboard/** — Analytics, reports, summaries.
6. **automation/** — Cron jobs / rotation logic.

## Database Design (Simplified)
- `User`: name, email, role, balance.
- `Expense`: title, amount, category, payer, split_type.
- `ExpenseSplit`: expense_id, member_id, share.
- `RecurringExpense`: type, frequency, amount, next_due_date.
- `Settlement`: payer_id, receiver_id, amount, date.

## Key Workflows
### 1. Add Expense
1. User logs in.
2. Creates expense → select members → choose split type.
3. System calculates owed amounts.
4. Updates balances.

### 2. Recurring Expense
1. System checks due items (rent, electricity, water).
2. Auto-generates expenses based on cycle.
3. Updates debts automatically.

### 3. Water Refill Rotation
1. Maintain rotation list.
2. Assign next person automatically.
3. Record expense entry.

## API Blueprint
- `/api/auth/` — Login/Register
- `/api/users/` — Manage members
- `/api/expenses/` — CRUD expenses
- `/api/recurring/` — Manage recurring types
- `/api/dashboard/` — Stats & summaries
- `/api/settlements/` — Debt settlements

## Deployment
- SQLite for development.
- Docker support (optional).
- Nginx/Gunicorn for production.

---
**End of Blueprint**
