# API Integration Analysis & TODO List

## 📊 Current API Endpoints Status

### ✅ **IMPLEMENTED APIs**

#### Authentication (`/api/v1/auth/`)
- ✅ `POST /api/v1/auth/login/` - User login (JWT tokens)
- ✅ `POST /api/v1/auth/refresh/` - Refresh JWT token

#### Members (`/api/v1/members/`)
- ✅ `GET /api/v1/members/` - List all members (authenticated users)
- ✅ `GET /api/v1/members/me/` - Get current user profile
- ✅ `PATCH /api/v1/members/{id}/update_profile/` - Update user profile (name, phone, avatar)
- ⚠️ `POST /api/v1/members/` - Create member (Admin only - used in register form but needs proper handling)

#### Expenses (`/api/v1/expenses/`)
- ✅ `GET /api/v1/expenses/categories/` - List all categories
- ✅ `GET /api/v1/expenses/expenses/` - List expenses (with filters: date_from, date_to, member)
- ✅ `GET /api/v1/expenses/expenses/{id}/` - Get expense details
- ✅ `POST /api/v1/expenses/expenses/` - Create expense
- ⚠️ `PATCH /api/v1/expenses/expenses/{id}/` - Update expense (exists but not integrated in frontend)
- ⚠️ `DELETE /api/v1/expenses/expenses/{id}/` - Delete expense (exists but not integrated in frontend)
- ✅ `GET /api/v1/expenses/balance/summary/` - Get balance summary
- ✅ `POST /api/v1/expenses/settlements/` - Create settlement

#### Dashboard (`/api/v1/dashboard/`)
- ✅ `GET /api/v1/dashboard/summary/` - Dashboard summary (total_spend, pending_dues, credit, recent_expenses)

#### Recurring (`/api/v1/recurring/`)
- ✅ `GET /api/v1/recurring/upcoming/` - Get upcoming recurring expenses
- ⚠️ `GET /api/v1/recurring/rules/` - List recurring rules (exists but not used in frontend)
- ⚠️ `POST /api/v1/recurring/rules/` - Create recurring rule (exists but not used in frontend)
- ⚠️ `PATCH /api/v1/recurring/rules/{id}/` - Update recurring rule (exists but not used in frontend)
- ⚠️ `DELETE /api/v1/recurring/rules/{id}/` - Delete recurring rule (exists but not used in frontend)

---

## ❌ **MISSING APIs & INTEGRATIONS**

### 🔴 **Critical Missing APIs**

#### 1. **Password Reset/Forgot Password**
- ❌ `POST /api/v1/auth/password/reset/` - Request password reset
- ❌ `POST /api/v1/auth/password/reset/confirm/` - Confirm password reset with token
- **Frontend Reference**: `templates/auth/login.html` line 190 - "Forgot your password?" link (no functionality)

#### 2. **User Registration (Admin Only)**
- ✅ `POST /api/v1/members/` - Create member (Admin only - correctly implemented)
- **Note**: Public registration removed - only admins can create users
- **Frontend Reference**: `templates/auth/register.html` - Should be admin-only or removed

#### 3. **Expense Edit/Delete Operations with Admin Approval**
- ⚠️ `PATCH /api/v1/expenses/expenses/{id}/` - Update expense (API exists, needs approval workflow)
- ⚠️ `DELETE /api/v1/expenses/expenses/{id}/` - Delete expense (API exists, needs approval workflow)
- ❌ `POST /api/v1/expenses/expenses/{id}/request_edit/` - Request edit approval (NEW)
- ❌ `POST /api/v1/expenses/expenses/{id}/approve_edit/` - Admin approve edit request (NEW)
- ❌ `GET /api/v1/expenses/expenses/{id}/edit_status/` - Get edit approval status (NEW)
- **Frontend Reference**: `templates/expenses/list.html` - No edit/delete buttons in expense detail modal
- **Requirement**: Users can only edit expenses after admin approval

#### 4. **Settlement Management with Confirmation Workflow**
- ⚠️ `GET /api/v1/expenses/settlements/` - List settlements (API exists via ViewSet, not used in frontend)
- ⚠️ `GET /api/v1/expenses/settlements/{id}/` - Get settlement details
- ⚠️ `PATCH /api/v1/expenses/settlements/{id}/` - Update settlement
- ⚠️ `DELETE /api/v1/expenses/settlements/{id}/` - Delete settlement
- ❌ `POST /api/v1/expenses/settlements/{id}/confirm/` - Receiver confirm settlement (NEW)
- ❌ `POST /api/v1/expenses/settlements/bulk/` - Create bulk settlement for multiple expenses (NEW)
- ❌ `POST /api/v1/expenses/settlements/{id}/upload_slip/` - Upload transaction slip (NEW)
- **Frontend Reference**: No settlement history/list view exists
- **Requirement**: Settlements require receiver confirmation before clearing debts
- **Requirement**: Support bulk settlements for multiple expenses
- **Requirement**: Payment mode (Cash/Bank) and transaction slip upload for Bank payments

#### 5. **Reports & Exports**
- ⚠️ `GET /api/v1/dashboard/reports/monthly/` - Monthly report (API exists, frontend integration missing)
- ⚠️ `GET /api/v1/dashboard/reports/excel/` - Excel export (API exists, frontend integration missing)
- ⚠️ `GET /api/v1/dashboard/reports/pdf/` - PDF export (API exists, frontend integration missing)
- ⚠️ `GET /api/v1/dashboard/admin/stats/` - Admin statistics (API exists, frontend integration missing)
- **Frontend Reference**: `templates/reports/monthly_pdf.html` exists but not linked/used

#### 6. **Recurring Expenses Management**
- ⚠️ `GET /api/v1/recurring/rules/` - List recurring rules (API exists, frontend integration missing)
- ⚠️ `POST /api/v1/recurring/rules/` - Create recurring rule (API exists, frontend integration missing)
- ⚠️ `PATCH /api/v1/recurring/rules/{id}/` - Update recurring rule (API exists, frontend integration missing)
- ⚠️ `DELETE /api/v1/recurring/rules/{id}/` - Delete recurring rule (API exists, frontend integration missing)
- ⚠️ `POST /api/v1/recurring/trigger/` - Manually trigger recurring expense (API exists, frontend integration missing)
- ⚠️ `GET /api/v1/recurring/water-duty/` - Get water duty rotation (API exists, frontend integration missing)
- **Frontend Reference**: Dashboard shows upcoming recurring but no management UI

#### 7. **Category Management (Admin)**
- ⚠️ `POST /api/v1/expenses/categories/` - Create category (API exists via ViewSet, frontend integration missing)
- ⚠️ `PATCH /api/v1/expenses/categories/{id}/` - Update category (API exists via ViewSet, frontend integration missing)
- ⚠️ `DELETE /api/v1/expenses/categories/{id}/` - Delete category (API exists via ViewSet, frontend integration missing)
- **Frontend Reference**: No category management UI exists

#### 8. **Notification System**
- ❌ `GET /api/v1/notifications/` - List all notifications for current user (NEW)
- ❌ `GET /api/v1/notifications/{id}/` - Get notification details (NEW)
- ❌ `PATCH /api/v1/notifications/{id}/mark_read/` - Mark notification as read (NEW)
- ❌ `POST /api/v1/notifications/mark_all_read/` - Mark all as read (NEW)
- ❌ `GET /api/v1/notifications/unread_count/` - Get unread notification count (NEW)
- **Frontend Reference**: No notification UI exists
- **Requirement**: Notifications for expense edit approvals and settlement confirmations
- **Requirement**: Categorized notifications (expense_approval, settlement_request, etc.)

#### 9. **Admin Management Pages**
- ❌ `GET /api/v1/admin/users/` - List all users with management options (NEW)
- ❌ `PATCH /api/v1/admin/users/{id}/` - Update user (activate/deactivate, change role) (NEW)
- ❌ `DELETE /api/v1/admin/users/{id}/` - Delete user (NEW)
- ❌ `GET /api/v1/admin/expenses/pending_approvals/` - List expenses pending edit approval (NEW)
- ❌ `GET /api/v1/admin/settlements/pending_confirmations/` - List settlements pending confirmation (NEW)
- ❌ `GET /api/v1/admin/config/` - Get configuration settings (NEW)
- ❌ `PATCH /api/v1/admin/config/` - Update configuration settings (NEW)
- **Frontend Reference**: No admin management pages exist
- **Requirement**: Admin pages for User, Expense, Settlement, Category, and Configuration management
- **Configuration includes**: Water expense per month, room rent amount, room rent date, room rent due date, etc.

---

## 🔧 **Frontend Operations Analysis**

### **Dashboard (`templates/dashboard/home.html`)**
- ✅ Loads dashboard summary - **INTEGRATED**
- ✅ Loads user profile - **INTEGRATED**
- ✅ Loads upcoming recurring - **INTEGRATED**
- ❌ No link to reports/exports
- ❌ No admin stats display (if admin user)

### **Expenses List (`templates/expenses/list.html`)**
- ✅ Lists expenses with filters - **INTEGRATED**
- ✅ Shows expense details modal - **INTEGRATED**
- ❌ No edit expense button/functionality
- ❌ No delete expense button/functionality
- ❌ No expense detail edit form

### **Add Expense (`templates/expenses/add.html`)**
- ✅ Creates expense - **INTEGRATED**
- ✅ Loads categories - **INTEGRATED**
- ✅ Loads members - **INTEGRATED**
- ❌ No edit mode (should support editing existing expense)

### **Balance Summary (`templates/balance/summary.html`)**
- ✅ Shows balance summary - **INTEGRATED**
- ✅ Shows simplified debts - **INTEGRATED**
- ✅ "Settle Up" button - **INTEGRATED**
- ❌ No settlement history/list

### **Settle Up (`templates/balance/settle.html`)**
- ✅ Creates settlement - **INTEGRATED**
- ✅ Loads members - **INTEGRATED**
- ❌ No settlement history/list view
- ❌ No edit/delete settlement functionality

### **Profile (`templates/profile.html`)**
- ✅ Loads user profile - **INTEGRATED**
- ✅ Updates profile - **INTEGRATED**
- ✅ Logout functionality - **INTEGRATED**
- ❌ No password change functionality
- ❌ No account deletion

### **Login (`templates/auth/login.html`)**
- ✅ Login functionality - **INTEGRATED**
- ❌ "Forgot password" link - **NO FUNCTIONALITY**
- ✅ "Sign up" link - **EXISTS** (but uses wrong endpoint)

### **Register (`templates/auth/register.html`)**
- ⚠️ Registration form exists - **SHOULD BE ADMIN-ONLY** (only admins can create users)
- ❌ No admin user creation page exists

---

## 📋 **TODO LIST - Complete Implementation Guide**

### **PHASE 1: Authentication & User Management**

#### TODO 1.1: Create Admin User Management Page
**Priority**: High  
**Status**: Missing  
**Endpoints**: 
- `GET /api/v1/admin/users/` - List all users
- `POST /api/v1/members/` - Create user (admin only, already exists)
- `PATCH /api/v1/admin/users/{id}/` - Update user
- `DELETE /api/v1/admin/users/{id}/` - Delete user

**Description**: Create admin-only page for managing users (create, edit, activate/deactivate, delete).

**Implementation Steps**:
1. Create admin users list page (`templates/admin/users.html`)
2. Add route: `path('admin/users/', admin_users_view, name='admin-users')`
3. Create view: `admin_users_view` (admin only check)
4. Fetch users: `api.get('/admin/users/')` or use existing `/members/` endpoint
5. Display users in table with:
   - Email, Name, Phone
   - Role (Admin/Member)
   - Status (Active/Inactive)
   - Date Joined
   - Actions (Edit, Delete, Activate/Deactivate)
6. Create add/edit user form (`templates/admin/user_form.html`)
7. Implement create functionality (use existing `/members/` POST endpoint)
8. Implement edit functionality
9. Implement delete functionality
10. Add activate/deactivate toggle
11. Link from admin dashboard or navigation

**Acceptance Criteria**:
- Only admins can access user management
- Admins can create new users
- Admins can edit user details
- Admins can activate/deactivate users
- Admins can delete users
- User list displays correctly

---

#### TODO 1.2: Implement Password Reset Flow
**Priority**: High  
**Status**: Missing  
**Endpoints**: 
- `POST /api/v1/auth/password/reset/` - Request reset
- `POST /api/v1/auth/password/reset/confirm/` - Confirm reset

**Description**: Implement complete password reset functionality with email-based token verification.

**Implementation Steps**:
1. Install `django-rest-passwordreset` or implement custom solution
2. Create `PasswordResetRequestView` that:
   - Accepts email
   - Generates reset token
   - Sends email with reset link (or returns token for development)
3. Create `PasswordResetConfirmView` that:
   - Accepts token and new password
   - Validates token
   - Updates user password
4. Add URL patterns in `accounts/urls.py`
5. Create password reset request page (`templates/auth/password_reset.html`)
6. Create password reset confirm page (`templates/auth/password_reset_confirm.html`)
7. Update login page "Forgot password" link to navigate to reset page
8. Configure email backend (use console backend for development)

**Acceptance Criteria**:
- Users can request password reset via email
- Reset token is generated and sent
- Users can reset password with valid token
- Invalid/expired tokens are rejected
- Frontend forms are functional

---

#### TODO 1.3: Implement Password Change (Authenticated Users)
**Priority**: Medium  
**Status**: Missing  
**Endpoint**: `POST /api/v1/auth/password/change/`  
**Description**: Allow authenticated users to change their password.

**Implementation Steps**:
1. Create `PasswordChangeSerializer` in `accounts/serializers.py`
2. Create `PasswordChangeView` in `accounts/views.py` that:
   - Requires authentication
   - Validates current password
   - Updates to new password
3. Add URL pattern
4. Add password change form to profile page (`templates/profile.html`)
5. Add UI section for password change with current password, new password, confirm password fields

**Acceptance Criteria**:
- Authenticated users can change password
- Current password must be verified
- New password must meet requirements
- Success message displayed

---

### **PHASE 2: Expense Management Enhancements**

#### TODO 2.1: Add Expense Edit Request & Approval Workflow
**Priority**: High  
**Status**: Missing  
**Endpoints**: 
- `POST /api/v1/expenses/expenses/{id}/request_edit/` - Request edit approval
- `POST /api/v1/expenses/expenses/{id}/approve_edit/` - Admin approve edit (NEW)
- `GET /api/v1/expenses/expenses/{id}/edit_status/` - Get edit approval status
- `PATCH /api/v1/expenses/expenses/{id}/` - Update expense (only if approved)

**Description**: Implement approval workflow where users request to edit expenses, and admins must approve before editing is allowed.

**Implementation Steps**:
1. Add `edit_requested` and `edit_approved` fields to Expense model (or create ExpenseEditRequest model)
2. Create `ExpenseEditRequestSerializer` in `expenses/serializers.py`
3. Create `request_edit` action in `ExpenseViewSet`:
   - User can request edit for their own expenses
   - Creates edit request with proposed changes
   - Sets status to "pending"
4. Create `approve_edit` action in `ExpenseViewSet` (admin only):
   - Admin can approve/reject edit requests
   - If approved, allows user to edit
5. Update `update` method to check `edit_approved` status
6. Create edit request page (`templates/expenses/request_edit.html`)
7. Add "Request Edit" button in expense detail modal
8. Create admin approval page (`templates/admin/expense_approvals.html`)
9. Add route: `path('admin/expenses/approvals/', expense_approvals_view, name='expense-approvals')`
10. Display pending edit requests with approve/reject buttons
11. After approval, allow user to edit expense
12. Send notification to user when approved/rejected

**Acceptance Criteria**:
- Users can request to edit their expenses
- Admins see pending edit requests
- Admins can approve/reject requests
- Users can only edit after approval
- Notifications sent on approval/rejection
- Edit status is visible in expense details

---

#### TODO 2.2: Add Delete Expense Functionality
**Priority**: High  
**Status**: API exists, Frontend missing  
**Endpoint**: `DELETE /api/v1/expenses/expenses/{id}/`  
**Description**: Allow users to delete expenses they created (or admins to delete any expense).

**Implementation Steps**:
1. Verify API endpoint works correctly (check permissions in `ExpenseViewSet.destroy()`)
2. Add "Delete" button in expense detail modal (`templates/expenses/list.html`)
3. Add confirmation dialog before deletion
4. Call `api.delete('/expenses/expenses/{id}/')`
5. Handle success: Show toast, close modal, refresh expense list
6. Handle errors: Display error message

**Acceptance Criteria**:
- Users can delete expenses they created
- Admins can delete any expense
- Confirmation dialog prevents accidental deletion
- Balance recalculates after deletion
- Expense is removed from list

---

#### TODO 2.3: Add Expense Detail Edit/Delete Buttons to Modal
**Priority**: Medium  
**Status**: Missing  
**Description**: Add edit and delete buttons to the expense detail modal for quick actions.

**Implementation Steps**:
1. Update expense detail modal in `templates/expenses/list.html`
2. Add "Edit" button that navigates to edit page or opens edit form
3. Add "Delete" button with confirmation
4. Style buttons appropriately (Edit: purple, Delete: red)
5. Only show buttons if user has permission (paid_by or admin)

**Acceptance Criteria**:
- Edit and Delete buttons visible in modal
- Buttons only show for authorized users
- Actions work correctly

---

### **PHASE 3: Settlement Management**

#### TODO 3.1: Create Settlement with Confirmation Workflow
**Priority**: High  
**Status**: Missing  
**Endpoints**: 
- `POST /api/v1/expenses/settlements/` - Create settlement (update to include payment_mode, transaction_slip)
- `POST /api/v1/expenses/settlements/{id}/confirm/` - Receiver confirm settlement (NEW)
- `POST /api/v1/expenses/settlements/bulk/` - Create bulk settlement (NEW)
- `POST /api/v1/expenses/settlements/{id}/upload_slip/` - Upload transaction slip (NEW)

**Description**: Implement settlement confirmation workflow where receiver must confirm before debts are cleared. Support bulk settlements and payment modes.

**Implementation Steps**:
1. Update Settlement model to add:
   - `status` field (pending, confirmed, rejected)
   - `payment_mode` field (Cash, Bank)
   - `transaction_slip` field (ImageField, optional for Bank)
   - `confirmed_by` field (ForeignKey to User)
   - `confirmed_at` field (DateTimeField)
2. Update `SettlementSerializer` to include new fields
3. Update `create` method in `SettlementViewSet`:
   - Set status to "pending" by default
   - Only clear debts after confirmation
4. Create `confirm` action in `SettlementViewSet`:
   - Receiver can confirm settlement
   - Updates status to "confirmed"
   - Clears debts only after confirmation
5. Create `bulk` action in `SettlementViewSet`:
   - Accept list of expense IDs
   - Calculate total amount
   - Create single settlement for multiple expenses
   - Receiver confirms all at once
6. Update settlement form (`templates/balance/settle.html`):
   - Add payment mode selector (Cash/Bank)
   - Add transaction slip upload (show only for Bank)
   - Add expense selection for bulk settlement
7. Create settlement confirmation page (`templates/settlements/confirm.html`)
8. Add "Confirm" button for pending settlements
9. Update balance calculation to only consider confirmed settlements
10. Send notification to receiver when settlement is created
11. Send notification to payer when settlement is confirmed

**Acceptance Criteria**:
- Settlements require receiver confirmation
- Payment mode (Cash/Bank) is selectable
- Transaction slip can be uploaded for Bank payments
- Bulk settlements work for multiple expenses
- Debts only clear after confirmation
- Notifications sent appropriately

---

#### TODO 3.2: Create Settlement History/List View with Filters
**Priority**: Medium  
**Status**: Missing  
**Endpoint**: `GET /api/v1/expenses/settlements/`  
**Description**: Display list of all settlements with filters and status indicators.

**Implementation Steps**:
1. Create settlement list page (`templates/settlements/list.html`)
2. Add route in `core/urls.py`: `path('settlements/', settlements_list_view, name='settlements-list')`
3. Create view in `core/views.py`: `settlements_list_view`
4. Fetch settlements from API: `api.get('/expenses/settlements/')`
5. Display settlements in table/card format with:
   - Date
   - Payer name
   - Receiver name
   - Amount
   - Payment mode
   - Status (Pending/Confirmed/Rejected)
   - Transaction slip (if Bank payment)
   - Notes
   - Actions (Confirm, View, Delete)
6. Add filters (date range, payer, receiver, status, payment_mode)
7. Add pagination if needed
8. Show "Confirm" button for pending settlements where user is receiver
9. Link from balance page or navigation

**Acceptance Criteria**:
- Settlement list displays all settlements
- Status is clearly indicated
- Filters work correctly
- Receiver can confirm from list
- Transaction slips are viewable
- Data is formatted clearly

---

### **PHASE 4: Notification System**

#### TODO 4.1: Implement Notification System
**Priority**: High  
**Status**: Missing  
**Endpoints**: 
- `GET /api/v1/notifications/` - List all notifications
- `GET /api/v1/notifications/{id}/` - Get notification details
- `PATCH /api/v1/notifications/{id}/mark_read/` - Mark as read
- `POST /api/v1/notifications/mark_all_read/` - Mark all as read
- `GET /api/v1/notifications/unread_count/` - Get unread count

**Description**: Create notification system for expense edit approvals and settlement confirmations.

**Implementation Steps**:
1. Create Notification model in `notifications/models.py`:
   - `user` (ForeignKey)
   - `type` (CharField: expense_approval, settlement_request, settlement_confirmed, etc.)
   - `title` (CharField)
   - `message` (TextField)
   - `related_object_type` (CharField: expense, settlement)
   - `related_object_id` (IntegerField)
   - `is_read` (BooleanField)
   - `created_at` (DateTimeField)
2. Create `NotificationSerializer` in `notifications/serializers.py`
3. Create `NotificationViewSet` in `notifications/views.py`:
   - List notifications for current user
   - Filter by type, read/unread
   - Mark as read functionality
4. Create notification creation helpers:
   - When expense edit is requested → notify admin
   - When expense edit is approved/rejected → notify user
   - When settlement is created → notify receiver
   - When settlement is confirmed → notify payer
5. Add URL patterns in `notifications/urls.py`
6. Create notification bell icon in header (`templates/partials/header.html`)
7. Show unread count badge
8. Create notification dropdown/modal (`templates/notifications/list.html`)
9. Display notifications grouped by category/type
10. Add "Mark as read" functionality
11. Add "Mark all as read" button
12. Link notifications to related objects (expense, settlement)
13. Auto-refresh notification count

**Acceptance Criteria**:
- Notification bell shows unread count
- Notifications are categorized (expense_approval, settlement_request, etc.)
- Users can view all notifications
- Users can mark notifications as read
- Notifications link to related objects
- Notifications are created automatically for relevant events

---

### **PHASE 5: Recurring Expenses Management**

#### TODO 5.1: Create Recurring Rules Management UI
**Priority**: Medium  
**Status**: Missing  
**Endpoints**: 
- `GET /api/v1/recurring/rules/`
- `POST /api/v1/recurring/rules/`
- `PATCH /api/v1/recurring/rules/{id}/`
- `DELETE /api/v1/recurring/rules/{id}/`

**Description**: Create full UI for managing recurring expense rules.

**Implementation Steps**:
1. Create recurring rules list page (`templates/recurring/rules.html`)
2. Add route: `path('recurring/rules/', recurring_rules_view, name='recurring-rules')`
3. Create view: `recurring_rules_view`
4. Fetch rules: `api.get('/recurring/rules/')`
5. Display rules in list with:
   - Title
   - Amount
   - Frequency
   - Next due date
   - Assigned member (for rotation)
   - Actions (Edit, Delete, Trigger)
6. Create add/edit form (`templates/recurring/add_rule.html`)
7. Implement create functionality
8. Implement edit functionality
9. Implement delete functionality
10. Add "Trigger Now" button that calls `POST /api/v1/recurring/trigger/`
11. Link from dashboard or navigation

**Acceptance Criteria**:
- Users can view all recurring rules
- Users can create new recurring rules
- Users can edit existing rules
- Users can delete rules
- Users can manually trigger recurring expenses
- Rules display correctly with all details

---

#### TODO 5.2: Add Water Duty Rotation Management
**Priority**: Low  
**Status**: Missing  
**Endpoint**: `GET /api/v1/recurring/water-duty/`  
**Description**: Display and manage water duty rotation among members.

**Implementation Steps**:
1. Create water duty page (`templates/recurring/water_duty.html`)
2. Add route: `path('recurring/water-duty/', water_duty_view, name='water-duty')`
3. Create view: `water_duty_view`
4. Fetch data: `api.get('/recurring/water-duty/')`
5. Display rotation schedule
6. Add ability to manually rotate (if API supports it)
7. Show current assignee and next assignee
8. Link from dashboard or navigation

**Acceptance Criteria**:
- Water duty rotation is displayed
- Current and next assignees are shown
- Rotation schedule is clear

---

### **PHASE 6: Reports & Exports**

#### TODO 6.1: Create Reports Page
**Priority**: Medium  
**Status**: Missing  
**Endpoints**: 
- `GET /api/v1/dashboard/reports/monthly/`
- `GET /api/v1/dashboard/reports/excel/`
- `GET /api/v1/dashboard/reports/pdf/`

**Description**: Create UI for viewing and downloading reports.

**Implementation Steps**:
1. Create reports page (`templates/reports/index.html`)
2. Add route: `path('reports/', reports_view, name='reports')`
3. Create view: `reports_view`
4. Add monthly report section:
   - Date picker for month/year
   - Fetch data: `api.get('/dashboard/reports/monthly/?year=2025&month=11')`
   - Display expenses, totals, breakdown
5. Add export buttons:
   - "Export to Excel" - calls `/dashboard/reports/excel/` and downloads file
   - "Export to PDF" - calls `/dashboard/reports/pdf/` and downloads file
6. Handle file downloads correctly
7. Add loading states
8. Link from dashboard or navigation

**Acceptance Criteria**:
- Monthly reports display correctly
- Excel export downloads file
- PDF export downloads file
- Reports show accurate data
- Date filters work

---

#### TODO 6.2: Add Admin Statistics Dashboard
**Priority**: Low  
**Status**: Missing  
**Endpoint**: `GET /api/v1/dashboard/admin/stats/`  
**Description**: Display admin-only statistics and insights.

**Implementation Steps**:
1. Create admin stats page (`templates/admin/stats.html`)
2. Add route: `path('admin/stats/', admin_stats_view, name='admin-stats')`
3. Create view: `admin_stats_view` (check if user is admin)
4. Fetch data: `api.get('/dashboard/admin/stats/')`
5. Display statistics:
   - Total members
   - Total expenses
   - Total settlements
   - Monthly spending trends
   - Member activity
   - Category breakdown
6. Add charts/visualizations (use Chart.js or similar)
7. Only accessible to admin users
8. Link from dashboard (admin only)

**Acceptance Criteria**:
- Admin stats page displays correctly
- Only admins can access
- Statistics are accurate
- Charts render properly

---

### **PHASE 7: Category Management (Admin)**

#### TODO 7.1: Create Category Management UI
**Priority**: Low  
**Status**: Missing  
**Endpoints**: 
- `POST /api/v1/expenses/categories/`
- `PATCH /api/v1/expenses/categories/{id}/`
- `DELETE /api/v1/expenses/categories/{id}/`

**Description**: Allow admins to manage expense categories.

**Implementation Steps**:
1. Create categories page (`templates/categories/list.html`)
2. Add route: `path('categories/', categories_view, name='categories')`
3. Create view: `categories_view` (admin only)
4. Fetch categories: `api.get('/expenses/categories/')`
5. Display categories in list with:
   - Name
   - Icon
   - Color (if applicable)
   - Actions (Edit, Delete)
6. Create add/edit form (`templates/categories/form.html`)
7. Implement create functionality
8. Implement edit functionality
9. Implement delete functionality
10. Link from admin section or navigation

**Acceptance Criteria**:
- Admins can view all categories
- Admins can create new categories
- Admins can edit categories
- Admins can delete categories
- Changes reflect in expense forms

---

### **PHASE 8: Admin Configuration Management**

#### TODO 8.1: Create Admin Configuration Management
**Priority**: Medium  
**Status**: Missing  
**Endpoints**: 
- `GET /api/v1/admin/config/` - Get configuration settings
- `PATCH /api/v1/admin/config/` - Update configuration settings

**Description**: Allow admins to manage system configuration settings like water expense per month, room rent amount, dates, etc.

**Implementation Steps**:
1. Create Configuration model in `core/models.py` or `admin/models.py`:
   - `key` (CharField, unique)
   - `value` (TextField)
   - `description` (TextField)
   - `data_type` (CharField: string, number, date, boolean)
2. Create `ConfigurationSerializer` in `admin/serializers.py`
3. Create `ConfigurationViewSet` in `admin/views.py` (admin only):
   - Get all configurations
   - Update configurations
4. Add default configurations:
   - `water_expense_per_month` (number)
   - `room_rent_amount` (number)
   - `room_rent_date` (date)
   - `room_rent_due_date` (date)
   - `number_of_users` (number)
5. Add URL patterns in `admin/urls.py`
6. Create configuration page (`templates/admin/config.html`)
7. Display configuration form with:
   - Water expense per month input
   - Room rent amount input
   - Room rent date picker
   - Room rent due date picker
   - Number of users input
   - Save button
8. Implement save functionality
9. Link from admin dashboard

**Acceptance Criteria**:
- Only admins can access configuration
- All configuration fields are editable
- Changes are saved correctly
- Configuration values are used in relevant calculations

---

### **PHASE 9: Frontend Enhancements**

#### TODO 9.1: Add Navigation Links
**Priority**: Medium  
**Status**: Missing  
**Description**: Add proper navigation links for all pages.

**Implementation Steps**:
1. Update bottom navigation to include all main sections
2. Add admin-only navigation items (if user is admin)
3. Add "Reports" link
4. Add "Recurring Rules" link
5. Add "Settlements" link
6. Ensure active state works correctly

**Acceptance Criteria**:
- All pages are accessible via navigation
- Admin-only items only show for admins
- Active states work correctly

---

#### TODO 9.2: Add Loading States & Error Handling
**Priority**: Medium  
**Status**: Partial  
**Description**: Improve loading states and error handling across all pages.

**Implementation Steps**:
1. Add loading spinners to all API calls
2. Add skeleton loaders for list views
3. Improve error messages
4. Add retry functionality for failed requests
5. Handle network errors gracefully
6. Add offline detection

**Acceptance Criteria**:
- Loading states are visible
- Errors are handled gracefully
- Users can retry failed operations
- Offline state is detected

---

#### TODO 9.3: Add Form Validation & User Feedback
**Priority**: Medium  
**Status**: Partial  
**Description**: Improve form validation and user feedback.

**Implementation Steps**:
1. Add client-side validation to all forms
2. Show inline error messages
3. Add success animations
4. Improve toast notifications
5. Add confirmation dialogs for destructive actions
6. Add form field validation (email format, password strength, etc.)

**Acceptance Criteria**:
- Forms validate before submission
- Error messages are clear
- Success feedback is visible
- Destructive actions require confirmation

---

## 📊 **Summary Statistics**

- **Total APIs Implemented**: 15
- **Total APIs Missing**: 18 (including new requirements)
- **Total Frontend Integrations Missing**: 15
- **Total TODOs**: 24

### **Priority Breakdown**
- **High Priority**: 7 TODOs (User Management, Expense Approval, Settlement Confirmation, Notifications, Bulk Settlement)
- **Medium Priority**: 12 TODOs
- **Low Priority**: 5 TODOs

### **New Requirements Added**
1. ✅ Admin-only user creation (removed public registration)
2. ✅ Expense edit approval workflow
3. ✅ Settlement confirmation workflow
4. ✅ Notification system
5. ✅ Bulk settlement functionality
6. ✅ Payment mode and transaction slip
7. ✅ Admin management pages
8. ✅ Configuration management

---

## 🎯 **Recommended Implementation Order**

1. **Week 1**: Admin User Management & Expense Approval Workflow (TODOs 1.1, 2.1)
2. **Week 2**: Settlement Confirmation & Bulk Settlement (TODOs 3.1, 3.2)
3. **Week 3**: Notification System (TODO 4.1)
4. **Week 4**: Recurring Expenses & Water Duty (TODOs 5.1, 5.2)
5. **Week 5**: Reports & Admin Features (TODOs 6.1, 6.2, 7.1, 8.1)
6. **Week 6**: Frontend Enhancements (TODOs 9.1, 9.2, 9.3)

---

## 📝 **Notes**

- All API endpoints should follow RESTful conventions
- All endpoints should return consistent error formats
- All frontend forms should validate input before submission
- All destructive actions should require confirmation
- All admin-only features should check permissions on both frontend and backend
- All API calls should handle errors gracefully
- All forms should show loading states during submission

