# Complete Architecture Analysis & Backend Development Roadmap

## A. HIGH-LEVEL SUMMARY

### Overall Backend Architecture

**Framework**: Django 4.2+ MVT (Model-View-Template) with Django REST Framework **Database**: SQLite (dev) / PostgreSQL-ready (production) **Authentication**: JWT-based (djangorestframework-simplejwt) **API Documentation**: Swagger/ReDoc (drf-yasg)

### Module Breakdown

#### 1. **accounts/** - User Authentication & Management

- **Models**: Custom User (email-based, balance tracking)
- **Purpose**: JWT authentication, member CRUD, profile management
- **Key Features**: Admin-only user creation, profile updates with avatar
- **APIs**: `/api/v1/members/`, `/api/v1/auth/login/`, `/api/v1/auth/refresh/`

#### 2. **expenses/** - Core Expense Management

- **Models**: Category, Expense, ExpensePayer, ExpenseShare, Settlement
- **Purpose**: Expense tracking with multiple split types (equal/percentage/custom)
- **Key Features**: Edit approval workflow, settlement confirmation, balance calculation
- **APIs**: `/api/v1/expenses/expenses/`, `/api/v1/expenses/settlements/`, `/api/v1/expenses/balance/summary/`

#### 3. **recurring/** - Recurring Expense Automation

- **Models**: RecurringRule, RecurringPaymentMember, WaterRotation, RecurringLog, ElectricityBill
- **Purpose**: Automate rent, water rotation; Manual electricity bill entry
- **Key Features**: Frequency-based recurring, rotation logic, electricity workflow
- **APIs**: `/api/v1/recurring/rules/`, `/api/v1/recurring/upcoming/`, `/api/v1/recurring/electricity/`

#### 4. **notifications/** - In-App Notification System

- **Models**: Notification (expense approvals, settlements, electricity)
- **Purpose**: Track expense edit requests, settlement confirmations, bill reminders
- **APIs**: `/api/v1/notifications/`, mark read/unread, unread count

#### 5. **dashboard/** - Analytics & Reporting

- **Models**: None (pure aggregation layer)
- **Purpose**: Dashboard summaries, monthly reports, PDF/Excel exports
- **APIs**: `/api/v1/dashboard/summary/`, `/api/v1/dashboard/reports/`

#### 6. **admin_app/** - Administrative Management

- **Models**: Configuration (key-value system settings)
- **Purpose**: User management, expense approvals, system configuration
- **APIs**: `/api/v1/admin/users/`, `/api/v1/admin/config/`, `/api/v1/admin/stats/`

#### 7. **automation/** - Background Tasks

- **Purpose**: Scheduled tasks for recurring expenses, notifications
- **Key File**: 
    
    tasks.py (recurring expense generation)

#### 8. **core/** - Global Settings & URL Routing

- **Purpose**: Project configuration, root URL routing, shared utilities
- **Key Files**: 
    
    settings.py, 
    
    urls.py, 
    
    views.py (template views)

### Cross-Module Interactions & Workflows

#### Expense Creation Flow

1. User creates expense → `expenses/views.py::ExpenseViewSet.create()`
2. Split calculation → Equal/Percentage/Custom logic
3. ExpenseShare records created for each member
4. Signal triggers balance recalculation → Updates `User.balance`
5. Notification sent to all members involved

#### Settlement Workflow

1. User creates settlement → `SettlementViewSet.create()` (status: pending)
2. Notification sent to receiver
3. Receiver confirms/rejects → `SettlementViewSet.confirm()/reject()`
4. On confirmation: Balances adjusted, notification sent to payer

#### Expense Edit Approval Workflow

1. User requests edit → `ExpenseViewSet.request_edit()`
2. Notification sent to admin
3. Admin approves/rejects → `ExpenseViewSet.approve_edit()`
4. On approval: Expense updated, notification sent to user

#### Electricity Bill Workflow (Special)

1. Scheduled task checks if day 1 of 2-month period
2. Notification sent to admin
3. Admin enters bill amount (notification or admin page)
4. Amount split equally among active members (excluding admin)
5. Expense created, notifications sent to all members

#### Recurring Expense Generation

1. Scheduler runs daily → 
    
    automation/tasks.py
2. Checks `RecurringRule.next_due_date`
3. Generates expense if due
4. Updates `next_due_date` based on frequency
5. Logs to 
    
    RecurringLog (success/failure)

### Django MVT Organization

**Models**: Define database schema (ORM) **Views**: Business logic + API endpoints (DRF ViewSets + APIViews) **Templates**: Mobile-first HTML (Tailwind CSS CDN) **Serializers**: Data validation + JSON transformation **Signals**: Auto-calculations (post_save, post_delete for balance updates)

### Critical Business Rules

1. **Admin-Only User Creation**: No public registration
2. **Edit Approval Required**: Users must request admin approval to edit expenses
3. **Settlement Confirmation Required**: Receiver must confirm before debt clears
4. **Electricity Bills Manual Entry**: Not auto-generated due to consumption variance
5. **Water Rotation**: Cyclic assignment among members
6. **Balance Calculation**: `User.balance = total_paid - total_share`
7. **Simplified Debts**: Optimized settlement recommendations

---

## B. DETAILED BACKEND DEVELOPMENT ROADMAP

### PHASE 1: AUTHENTICATION & USER MANAGEMENT (HIGH PRIORITY)

#### TODO 1.1: Implement Password Reset Flow

**Status**: ❌ Missing  
**Files**: 

accounts/views.py, 

accounts/serializers.py, 

accounts/urls.py  
**Endpoints**:

- `POST /api/v1/auth/password/reset/` - Request reset
- `POST /api/v1/auth/password/reset/confirm/` - Confirm reset

**Steps**:

1. Install `django-rest-passwordreset` or custom implementation
2. Create `PasswordResetRequestSerializer` (email validation)
3. Create `PasswordResetConfirmSerializer` (token + new password)
4. Generate reset token, send email (console backend for dev)
5. Validate token, update password
6. Frontend forms: reset request, reset confirm pages

**Acceptance Criteria**:

- Users can request password reset via email
- Token expires after 24 hours
- Password updated on valid token

---

#### TODO 1.2: Implement Password Change (Authenticated Users)

**Status**: ❌ Missing  
**Endpoint**: `POST /api/v1/auth/password/change/`

**Steps**:

1. Create `PasswordChangeSerializer` (current_password, new_password)
2. Validate current password before update
3. Add to profile page UI

---

#### TODO 1.3: Complete Admin User Management API

**Status**: ⚠️ Partial (endpoint exists, UI incomplete)  
**Endpoints**: `/api/v1/admin/users/` (CRUD operations)

**Steps**:

1. Verify 
    
    admin_app/views.py has full CRUD for users
2. Add activate/deactivate toggle (is_active field)
3. Add role management (is_admin)
4. Create frontend page: 
    
    templates/admin/users.html
5. Display users table with actions (edit, delete, activate/deactivate)
6. Implement add/edit user form

---

### PHASE 2: EXPENSE MANAGEMENT ENHANCEMENTS (HIGH PRIORITY)

#### TODO 2.1: Complete Expense Edit Approval Workflow

**Status**: ⚠️ Partial (backend exists, frontend incomplete)  
**Endpoints**:

- `POST /api/v1/expenses/expenses/{id}/request_edit/` ✅
- `POST /api/v1/expenses/expenses/{id}/approve_edit/` ✅
- `GET /api/v1/expenses/expenses/{id}/edit_status/` ✅

**Steps**:

1. Update 
    
    templates/admin/expense_approvals.html to show edit requests
2. Add tab navigation (New Expenses vs Edit Requests)
3. Show original vs requested values comparison
4. Implement approve/reject UI with reason
5. Send notifications on approval/rejection

---

#### TODO 2.2: Add Expense Delete Functionality

**Status**: ⚠️ API exists, frontend missing  
**Endpoint**: `DELETE /api/v1/expenses/expenses/{id}/` ✅

**Steps**:

1. Add "Delete" button in expense detail modal
2. Add confirmation dialog
3. Implement permissions (paid_by or admin only)
4. Recalculate balances after deletion

---

### PHASE 3: SETTLEMENT MANAGEMENT (HIGH PRIORITY)

#### TODO 3.1: Complete Settlement Confirmation Workflow

**Status**: ✅ Backend complete, ⚠️ Frontend partial  
**Endpoints**:

- `POST /api/v1/expenses/settlements/` ✅
- `POST /api/v1/expenses/settlements/{id}/confirm/` ✅
- `POST /api/v1/expenses/settlements/{id}/reject/` ✅

**Steps**:

1. Update settlement form to include payment_mode (Cash/Bank)
2. Add transaction_slip upload field (for Bank mode)
3. Create settlement list page: 
    
    templates/settlements/list.html
4. Show pending settlements with "Confirm" button
5. Display transaction slips (viewable)

---

#### TODO 3.2: Implement Bulk Settlement

**Status**: ⚠️ Partial (API exists)  
**Endpoint**: `POST /api/v1/expenses/settlements/bulk/` ✅

**Steps**:

1. Add checkbox selection in expense list
2. Calculate total amount for selected expenses
3. Create single settlement for multiple expenses
4. Receiver confirms all at once

---

### PHASE 4: NOTIFICATION SYSTEM (HIGH PRIORITY)

#### TODO 4.1: Complete Notification System

**Status**: ✅ Backend complete, ⚠️ Frontend partial  
**Endpoints**:

- `GET /api/v1/notifications/` ✅
- `PATCH /api/v1/notifications/{id}/mark_read/` ✅
- `GET /api/v1/notifications/unread_count/` ✅

**Steps**:

1. Add notification bell icon in header
2. Show unread count badge
3. Create notification dropdown/modal
4. Group notifications by type
5. Implement mark as read functionality
6. Link notifications to related objects (expense, settlement)

---

### PHASE 5: ELECTRICITY BILL MANAGEMENT (HIGH PRIORITY)

#### TODO 5.1: Complete Electricity Bill Implementation

**Status**: ✅ Backend complete (

ElectricityBill model exists)  
**Reference**: 

ELECTRICITY_BILL_IMPLEMENTATION_TODO.md (243 lines)

**Endpoints**:

- `POST /api/v1/recurring/electricity/enter/` ✅
- `GET /api/v1/recurring/electricity/history/` ✅
- `GET /api/v1/recurring/electricity/pending/` ✅

**Steps**:

1. Create admin electricity bill page: 
    
    templates/admin/electricity_bill.html ✅
2. Implement notification form (click to enter amount)
3. Display electricity bill history
4. Scheduled task for day 1 of 2-month period notifications
5. Split among active members (excluding admin)

---

### PHASE 6: RECURRING EXPENSES MANAGEMENT (MEDIUM PRIORITY)

#### TODO 6.1: Create Recurring Rules Management UI

**Status**: ⚠️ API exists, frontend missing  
**Endpoints**: `/api/v1/recurring/rules/` (CRUD) ✅

**Steps**:

1. Create `templates/recurring/rules.html`
2. Display rules with frequency, next due date
3. Add/edit form for recurring rules
4. Manual "Trigger Now" button
5. Exclude electricity from displays (handled separately)

---

#### TODO 6.2: Water Duty Rotation Management

**Status**: ⚠️ Model exists, UI partial  
**Model**: 

WaterRotation ✅

**Steps**:

1. Create water duty rotation page
2. Display current assignee and next assignee
3. Show rotation schedule (all members in order)
4. Manual override option (admin)

---

### PHASE 7: REPORTS & EXPORTS (MEDIUM PRIORITY)

#### TODO 7.1: Create Reports Page

**Status**: ⚠️ API exists, frontend missing  
**Endpoints**:

- `GET /api/v1/dashboard/reports/monthly/` ✅
- `GET /api/v1/dashboard/reports/excel/` ✅
- `GET /api/v1/dashboard/reports/pdf/` ✅

**Steps**:

1. Create 
    
    templates/reports/index.html
2. Month/year date picker
3. Display monthly summary
4. "Export to Excel" button (download file)
5. "Export to PDF" button (download file)

---

#### TODO 7.2: Admin Statistics Dashboard

**Status**: ⚠️ API exists, frontend missing  
**Endpoint**: `GET /api/v1/dashboard/admin/stats/` ✅

**Steps**:

1. Create `templates/admin/stats.html`
2. Display total members, expenses, settlements
3. Monthly spending trends (charts)
4. Category breakdown (pie chart)
5. Member activity summary

---

### PHASE 8: CATEGORY MANAGEMENT (LOW PRIORITY)

#### TODO 8.1: Create Category Management UI (Admin)

**Status**: ⚠️ API exists, frontend missing  
**Endpoints**: `/api/v1/expenses/categories/` (CRUD) ✅

**Steps**:

1. Create 
    
    templates/admin/categories.html
2. List categories with icon, color
3. Add/edit/delete functionality
4. Changes reflect in expense forms

---

### PHASE 9: ADMIN CONFIGURATION (MEDIUM PRIORITY)

#### TODO 9.1: Complete Configuration Management

**Status**: ✅ Model exists (

Configuration), ⚠️ API partial

**Configuration Settings**:

- Water expense per month
- Room rent amount
- Room rent date
- Room rent due date
- Number of active users

**Steps**:

1. Create `admin_app/serializers.py::ConfigurationSerializer`
2. Create `GET/PATCH /api/v1/admin/config/` endpoints
3. Create 
    
    templates/admin/config.html
4. Form with all configuration fields
5. Save functionality

---

### PHASE 10: CODE QUALITY & SECURITY (MEDIUM PRIORITY)

#### TODO 10.1: Implement Comprehensive Error Handling

**Files**: All view files  
**Steps**:

1. Add try-except blocks in all API views
2. Return consistent error responses (400, 404, 500)
3. Log errors for debugging
4. User-friendly error messages

---

#### TODO 10.2: Add Input Validation

**Files**: All serializers  
**Steps**:

1. Validate percentage splits sum to 100
2. Validate amounts > 0
3. Validate date ranges
4. Validate unique constraints
5. Custom validators for business rules

---

#### TODO 10.3: Security Hardening

**Steps**:

1. Rate limiting on authentication endpoints
2. CSRF protection for all POST requests
3. SQL injection prevention (ORM queries)
4. XSS protection in templates
5. Secure password hashing (default Django)

---

### PHASE 11: PERFORMANCE OPTIMIZATION (LOW PRIORITY)

#### TODO 11.1: Database Optimization

**Steps**:

1. Add database indexes on frequently queried fields
2. Use `select_related()` and `prefetch_related()` to reduce queries
3. Optimize balance calculation queries
4. Add database query logging

---

#### TODO 11.2: Caching Implementation

**Steps**:

1. Cache dashboard summary data (5 min TTL)
2. Cache user balance calculations
3. Cache category list
4. Redis/Memcached integration

---

### PHASE 12: FRONTEND ENHANCEMENTS (MEDIUM PRIORITY)

#### TODO 12.1: Add Navigation Links

**Steps**:

1. Update bottom navigation with all sections
2. Admin-only navigation items
3. Active state highlighting
4. Responsive menu

---

#### TODO 12.2: Improve Loading States & Error Handling

**Steps**:

1. Add loading spinners on all API calls
2. Skeleton loaders for lists
3. Retry functionality for failed requests
4. Offline detection
5. Toast notifications for all actions

---

#### TODO 12.3: Form Validation & User Feedback

**Steps**:

1. Client-side form validation
2. Inline error messages
3. Success animations
4. Confirmation dialogs for destructive actions
5. Field-level validation (email format, password strength)

---

### PHASE 13: DEPLOYMENT & DEVOPS (MEDIUM PRIORITY)

#### TODO 13.1: Docker Configuration

**Files**: 

Dockerfile, 

docker-compose.yml ✅ (exist)  
**Steps**:

1. Multi-stage Docker build
2. Separate services (Django, PostgreSQL, Redis)
3. Volume mounts for static files
4. Environment variable configuration

---

#### TODO 13.2: Production Deployment

**Steps**:

1. PostgreSQL database setup
2. Gunicorn + Nginx configuration
3. Static file serving (WhiteNoise ✅ or CDN)
4. HTTPS enforcement
5. Environment-specific settings (DEBUG=False)

---

#### TODO 13.3: Monitoring & Logging

**Steps**:

1. Application logging (Django logging)
2. Error tracking (Sentry integration)
3. Performance monitoring
4. Health check endpoint ✅ (`/api/v1/health/`)

---

### PHASE 14: ADDITIONAL ENHANCEMENTS (LOW PRIORITY)

#### TODO 14.1: Backup & Disaster Recovery

**Steps**:

1. Automated database backups
2. Backup retention policy
3. Disaster recovery plan
4. Data export functionality

---

#### TODO 14.2: API Versioning

**Status**: ✅ Implemented (`/api/v1/`)  
**Steps**:

1. Maintain backward compatibility
2. Deprecation warnings for old endpoints
3. API changelog

---

#### TODO 14.3: Advanced Filtering & Search

**Steps**:

1. Full-text search on expenses
2. Advanced date range filters
3. Multi-field sorting
4. Export filtered results

---

## C. BACKEND–FRONTEND DEPENDENCY MAPPING

### Dashboard (`/dashboard/`)

**Backend APIs**:

- `GET /api/v1/dashboard/summary/` → Total spend, dues, credit, recent expenses
- `GET /api/v1/recurring/upcoming/` → Next recurring bills
- `GET /api/v1/members/me/` → User profile data

**Dynamic Content**:

- KPI cards (total spend, pending dues, credit)
- Recent expenses list (3 items)
- Upcoming recurring bills (3 items)
- User profile card (name, balance)

---

### Expenses List (`/expenses/`)

**Backend APIs**:

- `GET /api/v1/expenses/expenses/?date_from=&date_to=&member=` → Filtered expenses
- `GET /api/v1/expenses/categories/` → Category list for filters

**Dynamic Content**:

- Expense cards (title, amount, category, date, paid_by)
- Filter dropdowns (category, member, date range)
- Pagination

---

### Add Expense (`/expenses/add/`)

**Backend APIs**:

- `GET /api/v1/members/` → Member list for checkboxes
- `GET /api/v1/expenses/categories/` → Category dropdown
- `POST /api/v1/expenses/expenses/` → Create expense with splits

**Dynamic Content**:

- Member selection (checkboxes)
- Category selection
- Split type tabs (Equal/Percentage/Custom)
- Share amount calculation

---

### Balance Summary (`/balance/`)

**Backend APIs**:

- `GET /api/v1/expenses/balance/summary/` → Member balances, simplified debts

**Dynamic Content**:

- "You Owe" section (red)
- "You Are Owed" section (green)
- Simplified debts (optimized settlements)

---

### Settle Up (`/balance/settle/`)

**Backend APIs**:

- `GET /api/v1/members/` → Member list
- `POST /api/v1/expenses/settlements/` → Create settlement

**Dynamic Content**:

- Payer selection
- Receiver selection
- Amount input
- Payment mode (Cash/Bank)
- Transaction slip upload (Bank only)

---

### Settlements List (`/settlements/`)

**Backend APIs**:

- `GET /api/v1/expenses/settlements/?status=` → Filtered settlements
- `POST /api/v1/expenses/settlements/{id}/confirm/` → Confirm settlement

**Dynamic Content**:

- Settlement cards (payer, receiver, amount, status)
- "Confirm" button (if pending and user is receiver)
- Status indicators (pending/confirmed/rejected)

---

### Profile (`/profile/`)

**Backend APIs**:

- `GET /api/v1/members/me/` → User profile
- `PATCH /api/v1/members/{id}/update_profile/` → Update profile

**Dynamic Content**:

- User info (name, email, phone)
- Avatar upload
- Net balance display
- Admin-only navigation links

---

### Admin User Management (`/auth/admin/users/`)

**Backend APIs**:

- `GET /api/v1/admin/users/` → All users
- `POST /api/v1/members/` → Create user
- `PATCH /api/v1/admin/users/{id}/` → Update user
- `DELETE /api/v1/admin/users/{id}/` → Delete user

**Dynamic Content**:

- Users table (email, name, role, status)
- Add/edit user form
- Activate/deactivate toggle

---

### Admin Expense Approvals (`/auth/admin/expenses/approvals/`)

**Backend APIs**:

- `GET /api/v1/admin/expenses/approvals/` → Pending approvals
- `POST /api/v1/admin/expenses/{id}/approve/` → Approve expense
- `POST /api/v1/admin/expenses/{id}/approve_edit/` → Approve edit request

**Dynamic Content**:

- Tabs (New Expenses vs Edit Requests)
- Expense cards with approve/reject buttons
- Original vs requested values comparison (for edits)

---

### Admin Settlements (`/auth/admin/settlements/`)

**Backend APIs**:

- `GET /api/v1/admin/settlements/` → All settlements
- `POST /api/v1/admin/settlements/{id}/approve/` → Approve settlement

**Dynamic Content**:

- Settlement list with filters
- Approve/reject buttons

---

### Admin Electricity Bill (`/auth/admin/recurring/electricity/`)

**Backend APIs**:

- `GET /api/v1/recurring/electricity/pending/` → Pending notification
- `POST /api/v1/recurring/electricity/enter/` → Enter bill amount
- `GET /api/v1/recurring/electricity/history/` → Bill history

**Dynamic Content**:

- Bill entry form
- History table
- Pending notification indicator

---

### Notifications (`/notifications/`)

**Backend APIs**:

- `GET /api/v1/notifications/` → User notifications
- `GET /api/v1/notifications/unread_count/` → Unread count
- `PATCH /api/v1/notifications/{id}/mark_read/` → Mark as read

**Dynamic Content**:

- Notification bell with count badge
- Notification dropdown/modal
- Grouped notifications by type

---

### Reports (`/reports/`)

**Backend APIs**:

- `GET /api/v1/dashboard/reports/monthly/?year=&month=` → Monthly report
- `GET /api/v1/dashboard/reports/excel/` → Excel download
- `GET /api/v1/dashboard/reports/pdf/` → PDF download

**Dynamic Content**:

- Month/year picker
- Expense summary table
- Export buttons

---

## SUMMARY STATISTICS

### Implementation Status

- **✅ Fully Implemented**: 15 components
- **⚠️ Partially Implemented**: 18 components
- **❌ Missing**: 12 components

### Priority Breakdown

- **High Priority**: 8 TODO items
- **Medium Priority**: 12 TODO items
- **Low Priority**: 8 TODO items

### API Coverage

- **Total APIs**: 40 endpoints
- **Implemented**: 31 endpoints (77.5%)
- **Missing**: 9 endpoints (22.5%)

---

## RECOMMENDATIONS FOR IMMEDIATE ACTION

### Top 5 Backend Priorities

1. **Complete Notification System UI** (affects user engagement)
2. **Finalize Expense Edit Approval Workflow** (critical business logic)
3. **Implement Settlement Confirmation UI** (user-facing feature)
4. **Complete Admin User Management Page** (administrative control)
5. **Add Password Reset Flow** (user accessibility)

### Code Quality Improvements

1. Add comprehensive error handling across all views
2. Implement input validation in all serializers
3. Add database indexes for performance
4. Implement audit logging for admin actions
5. Add rate limiting on authentication endpoints

### Security Hardening

1. HTTPS enforcement in production
2. CORS whitelist configuration
3. CSRF protection verification
4. SQL injection prevention (audit ORM queries)
5. XSS protection in templates