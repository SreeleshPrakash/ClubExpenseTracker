# Electricity Bill Implementation - TODO List

## Overview
This document outlines the implementation plan for removing Electricity from recurring bills and implementing a manual electricity bill entry system with notifications.

## Requirements Summary
1. **Remove Electricity from recurring bills** - Electricity bills vary based on power consumption, so they should not be auto-generated
2. **Notification System** - Admin receives notification on day 1 of every alternative 2-month period
3. **Bill Entry** - Admin can enter electricity bill amount either from:
   - Notification (click notification → enter amount)
   - Admin Profile → Recurring → Electricity page
4. **Auto-Split** - When admin enters amount, it gets split equally among all active members (excluding admin)
5. **User Notifications** - All active users receive notifications about their split amount

---

## Implementation Workflow

### Phase 1: Database & Models
- [ ] **Task 1.1**: Create `ElectricityBill` model
  - Fields: `period_start_date`, `period_end_date`, `total_amount`, `status` (pending/entered/processed), `entered_by`, `entered_at`, `processed_at`, `created_at`
  - Track which 2-month period the bill is for
  - Prevent duplicate entries for same period

- [ ] **Task 1.2**: Update `Notification` model
  - Add notification types: `electricity_bill_entry_reminder`, `electricity_bill_split`
  - Add `electricity_bill` foreign key (optional, nullable)

- [ ] **Task 1.3**: Create and run migrations
  - Migration for ElectricityBill table
  - Migration for Notification model updates

### Phase 2: Core Logic & Utilities
- [ ] **Task 2.1**: Create `recurring/electricity_utils.py`
  - Function: `check_and_create_electricity_notification()` - Check if it's day 1 of alternative 2-month period, create notification
  - Function: `get_next_electricity_period()` - Calculate next 2-month period dates
  - Function: `process_electricity_bill(amount, admin_user)` - Split amount, create expense, send notifications

- [ ] **Task 2.2**: Update `recurring/utils.py`
  - Modify `generate_recurring_expenses()` to exclude `type='electricity'` from processing
  - Add filter: `due_rules = due_rules.exclude(type='electricity')`

- [ ] **Task 2.3**: Create expense splitting logic
  - Get all active members excluding admin
  - Calculate split amount: `total_amount / active_members_count`
  - Create Expense with split_type='equal'
  - Create ExpenseShare for each active member
  - Create Category for "Electricity" if not exists

### Phase 3: API Endpoints
- [ ] **Task 3.1**: Create API endpoint `POST /api/v1/recurring/electricity/enter/`
  - Accept: `amount` (decimal), `period_start_date` (optional, auto-calculate if not provided)
  - Validate: Admin only, amount > 0, no duplicate for period
  - Call `process_electricity_bill()` to create expense and notifications
  - Return: Success response with expense details

- [ ] **Task 3.2**: Create API endpoint `GET /api/v1/recurring/electricity/history/`
  - Return list of all electricity bills (admin only)
  - Include: period dates, amount, status, entered_by, entered_at

- [ ] **Task 3.3**: Create API endpoint `GET /api/v1/recurring/electricity/pending/`
  - Return pending electricity bill notification (if exists)
  - Used to check if admin needs to enter bill

- [ ] **Task 3.4**: Update `recurring/urls.py`
  - Add routes for electricity endpoints

### Phase 4: Notification System
- [ ] **Task 4.1**: Update `notifications/utils.py`
  - Add `notify_electricity_bill_reminder()` - Create notification for admin
  - Add `notify_electricity_bill_split()` - Create notifications for all active users with their split amount

- [ ] **Task 4.2**: Create scheduled task in `automation/tasks.py`
  - Add `check_electricity_bill_notifications()` function
  - Run daily check: If day 1 of alternative 2-month period → create notification
  - Logic: Track last electricity bill date, calculate next period (2 months later), check if today is day 1

- [ ] **Task 4.3**: Update notification display
  - Show electricity bill entry form when admin clicks electricity notification
  - Display split amount in user notifications

### Phase 5: UI Components
- [ ] **Task 5.1**: Create notification UI component
  - Add input field and submit button in notification card for electricity bills
  - Handle form submission via API

- [ ] **Task 5.2**: Create admin electricity bill page
  - Template: `templates/admin/electricity_bill.html`
  - View: `admin_electricity_bill_view` in `admin_app/views.py`
  - Features:
    - Enter new electricity bill amount
    - View history of past electricity bills
    - Show pending notifications

- [ ] **Task 5.3**: Update admin profile page
  - Add link: "Electricity Bills" in Recurring section
  - Route: `/auth/admin/recurring/electricity/`

- [ ] **Task 5.4**: Update `templates/expenses/recurring.html`
  - Remove/hide electricity from recurring bills list
  - Add note: "Electricity bills are managed separately"

### Phase 6: Remove Electricity from Recurring
- [ ] **Task 6.1**: Update `RecurringRuleViewSet`
  - Filter out electricity type: `.exclude(type='electricity')`

- [ ] **Task 6.2**: Update `UpcomingRecurringAPIView`
  - Filter out electricity type

- [ ] **Task 6.3**: Update seed command
  - Remove electricity rule creation from `seed_recurring.py`

- [ ] **Task 6.4**: Update templates
  - Remove electricity references from recurring bills display

### Phase 7: Serializers & Data Layer
- [ ] **Task 7.1**: Create `ElectricityBillSerializer`
  - Fields: period_start_date, period_end_date, total_amount, status, entered_by, entered_at, processed_at
  - Include nested user info for entered_by

- [ ] **Task 7.2**: Update `recurring/serializers.py`
  - Add ElectricityBillSerializer

### Phase 8: Testing & Validation
- [ ] **Task 8.1**: Test notification creation
  - Verify notification is created on day 1 of alternative 2-month period
  - Test with different dates

- [ ] **Task 8.2**: Test bill entry from notification
  - Admin clicks notification → enters amount → expense created → users notified

- [ ] **Task 8.3**: Test bill entry from admin page
  - Admin navigates to electricity page → enters amount → expense created → users notified

- [ ] **Task 8.4**: Test expense splitting
  - Verify amount is split correctly (excluding admin)
  - Verify Expense and ExpenseShare records created
  - Verify all active users receive notifications

- [ ] **Task 8.5**: Test duplicate prevention
  - Try entering bill for same period twice → should fail

- [ ] **Task 8.6**: Test recurring bills exclusion
  - Verify electricity is not processed in recurring expense generation

---

## Technical Details

### Electricity Bill Period Calculation
- Start from a base date (e.g., Jan 1, 2025)
- Every 2 months: Jan-Feb, Mar-Apr, May-Jun, Jul-Aug, Sep-Oct, Nov-Dec
- Notification on day 1 of each period (Jan 1, Mar 1, May 1, etc.)

### Notification Flow
1. Scheduled task runs daily (or on day 1 of month)
2. Check if today is day 1 of alternative 2-month period
3. Check if notification already exists for this period
4. If not, create notification for admin
5. Admin enters amount → Process bill → Notify all users

### Expense Creation Flow
1. Admin enters amount via API
2. Validate: Admin user, amount > 0, no duplicate period
3. Get all active members (excluding admin)
4. Calculate split: `amount / active_members_count`
5. Create Category "Electricity" if not exists
6. Create Expense with:
   - title: "Electricity Bill - [Period]"
   - total_amount: entered amount
   - paid_by: admin (or first member, configurable)
   - split_type: 'equal'
   - date: current date
7. Create ExpenseShare for each active member
8. Create ElectricityBill record with status='processed'
9. Send notifications to all active users with their split amount

---

## Files to Create/Modify

### New Files
- `recurring/models.py` - Add ElectricityBill model
- `recurring/electricity_utils.py` - Electricity-specific utilities
- `templates/admin/electricity_bill.html` - Admin electricity bill page

### Files to Modify
- `recurring/models.py` - Update Notification model (if needed)
- `notifications/models.py` - Add notification types
- `notifications/utils.py` - Add notification functions
- `recurring/utils.py` - Exclude electricity from recurring
- `recurring/views.py` - Add electricity API endpoints
- `recurring/urls.py` - Add electricity routes
- `recurring/serializers.py` - Add ElectricityBillSerializer
- `automation/tasks.py` - Add electricity notification check
- `admin_app/views.py` - Add electricity bill view
- `core/urls.py` - Add electricity bill route
- `templates/expenses/recurring.html` - Remove electricity
- `templates/profile.html` - Add electricity link
- `templates/notifications/list.html` - Add electricity form
- `recurring/management/commands/seed_recurring.py` - Remove electricity

---

## API Endpoints Summary

```
POST   /api/v1/recurring/electricity/enter/          # Enter electricity bill amount
GET    /api/v1/recurring/electricity/history/        # Get electricity bill history
GET    /api/v1/recurring/electricity/pending/        # Get pending notification
GET    /auth/admin/recurring/electricity/            # Admin electricity page (web UI)
```

---

## Database Schema

### ElectricityBill Model
```python
class ElectricityBill(models.Model):
    period_start_date = models.DateField()
    period_end_date = models.DateField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20)  # pending, entered, processed
    entered_by = models.ForeignKey(User, on_delete=models.CASCADE)
    entered_at = models.DateTimeField(null=True, blank=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    expense = models.ForeignKey(Expense, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['period_start_date', 'period_end_date']
```

---

## Notes
- Ensure backward compatibility: Existing electricity recurring rules should be deactivated, not deleted
- Consider adding a setting for the base date of electricity billing periods
- Add logging for electricity bill processing for audit trail
- Consider adding ability to edit electricity bill before processing (if not yet processed)

