# Issues and Missing Implementations

## Overview
This document outlines all identified issues and missing implementations in the ClubExpenseSplit application, with detailed step-by-step instructions for each fix.

---

## HIGH PRIORITY ISSUES

### 1. Fix admin/settlements.html API endpoint mismatch

**Issue**: Currently using `/expenses/settlements/` instead of `/auth/admin/settlements/` for admin view

**Files to Modify**:
- `/home/sreelesh-p/MyAppsLatest/ClubExpenseSplit/templates/admin/settlements.html`

**Implementation Steps**:

#### Step 1: Update API endpoint in admin/settlements.html
```javascript
// In loadSettlements() function, change:
let url = '/expenses/settlements/';
// To:
let url = '/auth/admin/settlements/';
```

#### Step 2: Add admin-specific filtering options
```javascript
// Add filter for pending settlements only
if (currentFilter !== 'all') {
  if (currentFilter === 'pending') {
    url += '?status=pending';
  } else {
    url += `?status=${currentFilter}`;
  }
}
```

#### Step 3: Add approve/reject buttons in the settlement cards
```javascript
// In the settlement card HTML, add action buttons for pending settlements:
${settlement.status === 'pending' ? `
  <div class="flex gap-2 mt-2">
    <button onclick="approveSettlement(${settlement.id})" 
            class="flex-1 px-3 py-1 bg-green-600 text-white rounded text-sm hover:bg-green-700">
      Approve
    </button>
    <button onclick="rejectSettlement(${settlement.id})" 
            class="flex-1 px-3 py-1 bg-red-600 text-white rounded text-sm hover:bg-red-700">
      Reject
    </button>
  </div>
` : ''}
```

#### Step 4: Implement approve/reject functions
```javascript
async function approveSettlement(settlementId) {
  try {
    await api.post(`/auth/admin/settlements/${settlementId}/approve/`);
    api.showToast('Settlement approved successfully', 'success');
    loadSettlements();
  } catch (error) {
    api.showToast('Failed to approve settlement', 'error');
  }
}

async function rejectSettlement(settlementId) {
  const reason = prompt('Enter rejection reason:');
  if (!reason) return;
  
  try {
    await api.post(`/auth/admin/settlements/${settlementId}/reject/`, { reason });
    api.showToast('Settlement rejected successfully', 'success');
    loadSettlements();
  } catch (error) {
    api.showToast('Failed to reject settlement', 'error');
  }
}
```

#### Step 5: Backend API Implementation (Django)
```python
# In expenses/views.py or admin/views.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

@api_view(['POST'])
@permission_classes([IsAdminUser])
def approve_settlement(request, settlement_id):
    try:
        settlement = Settlement.objects.get(id=settlement_id)
        settlement.status = 'approved'
        settlement.approved_by = request.user
        settlement.approved_at = timezone.now()
        settlement.save()
        
        # Create notification for settlement creator
        Notification.objects.create(
            user=settlement.user,
            title='Settlement Approved',
            message=f'Your settlement of {settlement.amount} has been approved',
            notification_type='settlement_approved'
        )
        
        return Response({'message': 'Settlement approved successfully'})
    except Settlement.DoesNotExist:
        return Response({'error': 'Settlement not found'}, status=404)

@api_view(['POST'])
@permission_classes([IsAdminUser])
def reject_settlement(request, settlement_id):
    try:
        settlement = Settlement.objects.get(id=settlement_id)
        reason = request.data.get('reason', '')
        
        settlement.status = 'rejected'
        settlement.rejected_by = request.user
        settlement.rejected_at = timezone.now()
        settlement.rejection_reason = reason
        settlement.save()
        
        # Create notification for settlement creator
        Notification.objects.create(
            user=settlement.user,
            title='Settlement Rejected',
            message=f'Your settlement of {settlement.amount} has been rejected: {reason}',
            notification_type='settlement_rejected'
        )
        
        return Response({'message': 'Settlement rejected successfully'})
    except Settlement.DoesNotExist:
        return Response({'error': 'Settlement not found'}, status=404)
```

#### Step 6: URL Configuration
```python
# In urls.py, add:
path('auth/admin/settlements/<int:settlement_id>/approve/', approve_settlement, name='admin_approve_settlement'),
path('auth/admin/settlements/<int:settlement_id>/reject/', reject_settlement, name='admin_reject_settlement'),
```

#### Step 7: Testing
1. Login as admin
2. Navigate to `/auth/admin/settlements/`
3. Verify pending settlements show approve/reject buttons
4. Test approve functionality - settlement should change to approved status
5. Test reject functionality - settlement should change to rejected status
6. Verify notifications are sent to settlement creator

---

### 2. Implement expense edit approval workflow

**Issue**: Users can request expense edits but admin only receives notification, no approval UI

**Files to Modify**:
- `/home/sreelesh-p/MyAppsLatest/ClubExpenseSplit/templates/admin/expense_approvals.html`
- `/home/sreelesh-p/MyAppsLatest/ClubExpenseSplit/expenses/views.py`

**Implementation Steps**:

#### Step 1: Update admin/expense_approvals.html to show edit requests
```javascript
// In loadApprovals() function, check for edit requests
const response = await api.get('/auth/admin/expenses/approvals/');
allExpenses = response.data.approvals || [];

// Separate edit requests from new expenses
const editRequests = allExpenses.filter(exp => exp.edit_request);
const newExpenses = allExpenses.filter(exp => !exp.edit_request);
```

#### Step 2: Add tab navigation for edit requests vs new expenses
```html
<!-- Add tabs above the expense list -->
<div class="flex gap-2 mb-4">
  <button onclick="showTab('new')" id="tab-new" 
          class="flex-1 px-4 py-2 bg-purple-600 text-white rounded-lg text-sm">
    New Expenses (<span id="new-count">0</span>)
  </button>
  <button onclick="showTab('edits')" id="tab-edits" 
          class="flex-1 px-4 py-2 bg-gray-300 text-gray-700 rounded-lg text-sm">
    Edit Requests (<span id="edit-count">0</span>)
  </button>
</div>
```

#### Step 3: Implement tab switching logic
```javascript
function showTab(tab) {
  // Update tab styles
  document.querySelectorAll('[id^="tab-"]').forEach(btn => {
    btn.classList.remove('bg-purple-600', 'text-white');
    btn.classList.add('bg-gray-300', 'text-gray-700');
  });
  
  const activeTab = document.getElementById(`tab-${tab}`);
  activeTab.classList.remove('bg-gray-300', 'text-gray-700');
  activeTab.classList.add('bg-purple-600', 'text-white');
  
  // Filter and display expenses
  const filteredExpenses = tab === 'new' 
    ? allExpenses.filter(exp => !exp.edit_request)
    : allExpenses.filter(exp => exp.edit_request);
  
  renderExpenses(filteredExpenses);
}
```

#### Step 4: Show original vs edited values for edit requests
```javascript
// In renderExpenses(), add comparison for edit requests
if (expense.edit_request) {
  expenseDetails = `
    <div class="space-y-2">
      <div class="grid grid-cols-2 gap-2 text-sm">
        <div>
          <span class="text-gray-500">Original:</span>
          <p class="font-medium">₹${expense.original_amount}</p>
        </div>
        <div>
          <span class="text-gray-500">Requested:</span>
          <p class="font-medium text-blue-600">₹${expense.amount}</p>
        </div>
      </div>
      ${expense.original_description !== expense.description ? `
        <div class="text-sm">
          <span class="text-gray-500">Description change:</span>
          <p class="text-gray-700 line-through">${expense.original_description}</p>
          <p class="text-blue-600">${expense.description}</p>
        </div>
      ` : ''}
      <div class="text-sm text-gray-500">
        Requested by: ${expense.edit_requested_by_name} on ${new Date(expense.edit_requested_at).toLocaleDateString()}
      </div>
    </div>
  `;
}
```

#### Step 5: Backend API to return edit requests
```python
# In expenses/views.py
@api_view(['GET'])
@permission_classes([IsAdminUser])
def get_expense_approvals(request):
    # Get pending expenses
    pending_expenses = Expense.objects.filter(status='pending')
    
    # Get edit requests
    edit_requests = ExpenseEditRequest.objects.filter(status='pending')
    
    approvals = []
    
    # Add pending expenses
    for expense in pending_expenses:
        approvals.append({
            'id': expense.id,
            'amount': expense.amount,
            'description': expense.description,
            'category': expense.category.name,
            'payer': expense.payer.name,
            'date': expense.date,
            'status': 'pending',
            'edit_request': False,
            'created_at': expense.created_at
        })
    
    # Add edit requests
    for edit_req in edit_requests:
        approvals.append({
            'id': edit_req.expense.id,
            'amount': edit_req.requested_amount,
            'description': edit_req.requested_description,
            'original_amount': edit_req.expense.amount,
            'original_description': edit_req.expense.description,
            'category': edit_req.expense.category.name,
            'payer': edit_req.expense.payer.name,
            'date': edit_req.expense.date,
            'status': 'edit_pending',
            'edit_request': True,
            'edit_requested_by': edit_req.requested_by.id,
            'edit_requested_by_name': edit_req.requested_by.name,
            'edit_requested_at': edit_req.created_at
        })
    
    return Response({'approvals': approvals})
```

#### Step 6: Update approve/reject functions to handle edit requests
```javascript
async function approveEdit(expenseId) {
  try {
    // Check if this is an edit request
    const expense = allExpenses.find(exp => exp.id === expenseId);
    
    if (expense.edit_request) {
      await api.post(`/auth/admin/expenses/${expenseId}/approve_edit/`);
    } else {
      await api.post(`/auth/admin/expenses/${expenseId}/approve/`);
    }
    
    api.showToast('Approved successfully', 'success');
    await loadApprovals();
  } catch (error) {
    api.showToast('Failed to approve', 'error');
  }
}
```

#### Step 7: Backend API for edit approval
```python
@api_view(['POST'])
@permission_classes([IsAdminUser])
def approve_expense_edit(request, expense_id):
    try:
        edit_request = ExpenseEditRequest.objects.get(
            expense_id=expense_id, 
            status='pending'
        )
        
        # Apply the edits
        expense = edit_request.expense
        expense.amount = edit_request.requested_amount
        expense.description = edit_request.requested_description
        expense.save()
        
        # Update edit request status
        edit_request.status = 'approved'
        edit_request.approved_by = request.user
        edit_request.approved_at = timezone.now()
        edit_request.save()
        
        # Create notification
        Notification.objects.create(
            user=edit_request.requested_by,
            title='Expense Edit Approved',
            message=f'Your edit request for expense has been approved',
            notification_type='expense_edit_approved'
        )
        
        return Response({'message': 'Edit approved successfully'})
    except ExpenseEditRequest.DoesNotExist:
        return Response({'error': 'Edit request not found'}, status=404)
```

#### Step 8: Testing
1. Create an expense as regular user
2. Request edit for the expense
3. Login as admin
4. Navigate to `/auth/admin/expenses/approvals/`
5. Switch to "Edit Requests" tab
6. Verify edit request shows original vs requested values
7. Test approve - expense should be updated
8. Test reject - edit request should be rejected
9. Verify notifications are sent

---

### 3. Fix bottom_nav.html API endpoint

**Issue**: Still using `/api/v1/admin/users/` instead of `/api/v1/auth/admin/users/` in fetchUsersAndCategoriesForExpense

**Files to Modify**:
- `/home/sreelesh-p/MyAppsLatest/ClubExpenseSplit/templates/partials/bottom_nav.html`

**Implementation Steps**:

#### Step 1: Update the API endpoint
```javascript
// In fetchUsersAndCategoriesForExpense function, change:
const usersResponse = await axios.get('/api/v1/admin/users/', axiosConfig);
// To:
const usersResponse = await axios.get('/api/v1/auth/admin/users/', axiosConfig);
```

#### Step 2: Update the categories endpoint to be consistent
```javascript
// Also update categories to use consistent API base:
const categoriesResponse = await axios.get('/api/v1/expenses/categories/', axiosConfig);
```

#### Step 3: Testing
1. Open the app
2. Click the FAB button
3. Select "Add Expense"
4. Verify users and categories are loaded properly
5. Check browser console for any API errors

---

## MEDIUM PRIORITY ENHANCEMENTS

### 4. Admin notifications management

**Files to Create**:
- `/home/sreelesh-p/MyAppsLatest/ClubExpenseSplit/templates/admin/notifications.html`

**Files to Modify**:
- `/home/sreelesh-p/MyAppsLatest/ClubExpenseSplit/core/urls.py`
- `/home/sreelesh-p/MyAppsLatest/ClubExpenseSplit/core/views.py`

**Implementation Steps**:

#### Step 1: Create admin notifications template
```html
{% extends 'base.html' %}
{% load static %}

{% block title %}Notifications - Admin{% endblock %}

{% block content %}
{% include 'partials/header.html' with back_url="/dashboard/" %}

<div class="max-w-md mx-auto px-4 py-6 pb-24 bg-gray-100">
  <h2 class="text-xl font-semibold text-purple-600 mb-4">System Notifications</h2>
  
  <!-- Send System Notification -->
  <div class="glass-card mb-4">
    <h3 class="font-medium mb-3">Send System Notification</h3>
    <form id="system-notification-form">
      <div class="mb-3">
        <label class="block text-sm font-medium mb-1">Send To</label>
        <select id="notification-type" class="w-full px-3 py-2 border rounded-lg">
          <option value="all">All Users</option>
          <option value="admins">Admins Only</option>
          <option value="user">Specific User</option>
        </select>
      </div>
      <div class="mb-3" id="user-select-container" style="display:none;">
        <label class="block text-sm font-medium mb-1">Select User</label>
        <select id="user-select" class="w-full px-3 py-2 border rounded-lg">
          <!-- Users will be loaded here -->
        </select>
      </div>
      <div class="mb-3">
        <label class="block text-sm font-medium mb-1">Title</label>
        <input type="text" id="notification-title" required
               class="w-full px-3 py-2 border rounded-lg">
      </div>
      <div class="mb-3">
        <label class="block text-sm font-medium mb-1">Message</label>
        <textarea id="notification-message" required rows="3"
                  class="w-full px-3 py-2 border rounded-lg"></textarea>
      </div>
      <button type="submit" 
              class="w-full px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700">
        Send Notification
      </button>
    </form>
  </div>
  
  <!-- All Notifications List -->
  <div class="glass-card">
    <h3 class="font-medium mb-3">All Notifications</h3>
    <div id="notifications-list">
      <!-- Notifications will be loaded here -->
    </div>
  </div>
</div>

<script>
document.addEventListener('DOMContentLoaded', async function() {
  await checkAdminAccess();
  await loadUsers();
  await loadNotifications();
});

document.getElementById('notification-type').addEventListener('change', function() {
  const userContainer = document.getElementById('user-select-container');
  userContainer.style.display = this.value === 'user' ? 'block' : 'none';
});

document.getElementById('system-notification-form').addEventListener('submit', async function(e) {
  e.preventDefault();
  
  const type = document.getElementById('notification-type').value;
  const title = document.getElementById('notification-title').value;
  const message = document.getElementById('notification-message').value;
  const userId = type === 'user' ? document.getElementById('user-select').value : null;
  
  try {
    await api.post('/auth/admin/notifications/send/', {
      type: type,
      title: title,
      message: message,
      user_id: userId
    });
    
    api.showToast('Notification sent successfully', 'success');
    this.reset();
    await loadNotifications();
  } catch (error) {
    api.showToast('Failed to send notification', 'error');
  }
});

async function loadUsers() {
  try {
    const response = await api.get('/members/');
    const users = response.data.results || response.data;
    
    const userSelect = document.getElementById('user-select');
    userSelect.innerHTML = '<option value="">Select User</option>';
    
    users.forEach(user => {
      const option = document.createElement('option');
      option.value = user.id;
      option.textContent = user.name || user.email;
      userSelect.appendChild(option);
    });
  } catch (error) {
    console.error('Failed to load users:', error);
  }
}

async function loadNotifications() {
  try {
    const response = await api.get('/auth/admin/notifications/');
    const notifications = response.data.results || response.data;
    
    const listContainer = document.getElementById('notifications-list');
    
    if (notifications.length === 0) {
      listContainer.innerHTML = '<p class="text-center text-gray-500 py-4">No notifications found</p>';
      return;
    }
    
    listContainer.innerHTML = notifications.map(notif => `
      <div class="border-b pb-3 mb-3 last:border-b-0">
        <div class="flex justify-between items-start">
          <div class="flex-1">
            <h4 class="font-medium">${notif.title}</h4>
            <p class="text-sm text-gray-600">${notif.message}</p>
            <div class="text-xs text-gray-400 mt-1">
              To: ${notif.recipient_name || 'All Users'} • 
              ${new Date(notif.created_at).toLocaleString()}
            </div>
          </div>
          <button onclick="deleteNotification(${notif.id})" 
                  class="text-red-600 hover:text-red-700 text-sm">
            Delete
          </button>
        </div>
      </div>
    `).join('');
  } catch (error) {
    console.error('Failed to load notifications:', error);
  }
}

async function deleteNotification(notifId) {
  if (!confirm('Delete this notification?')) return;
  
  try {
    await api.delete(`/auth/admin/notifications/${notifId}/`);
    api.showToast('Notification deleted', 'success');
    await loadNotifications();
  } catch (error) {
    api.showToast('Failed to delete notification', 'error');
  }
}
</script>
{% endblock %}
```

#### Step 2: Backend API implementation
```python
# In notifications/views.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

@api_view(['GET'])
@permission_classes([IsAdminUser])
def get_all_notifications(request):
    notifications = Notification.objects.all().order_by('-created_at')
    
    data = []
    for notif in notifications:
        data.append({
            'id': notif.id,
            'title': notif.title,
            'message': notif.message,
            'recipient_name': notif.user.name if notif.user else 'All Users',
            'created_at': notif.created_at,
            'is_read': notif.is_read
        })
    
    return Response({'results': data})

@api_view(['POST'])
@permission_classes([IsAdminUser])
def send_system_notification(request):
    type = request.data.get('type')
    title = request.data.get('title')
    message = request.data.get('message')
    user_id = request.data.get('user_id')
    
    if type == 'all':
        users = User.objects.all()
    elif type == 'admins':
        users = User.objects.filter(is_staff=True)
    elif type == 'user' and user_id:
        users = User.objects.filter(id=user_id)
    else:
        return Response({'error': 'Invalid recipient'}, status=400)
    
    notifications = []
    for user in users:
        notif = Notification.objects.create(
            user=user,
            title=title,
            message=message,
            notification_type='system'
        )
        notifications.append(notif)
    
    return Response({
        'message': f'Notification sent to {len(notifications)} users',
        'count': len(notifications)
    })

@api_view(['DELETE'])
@permission_classes([IsAdminUser])
def delete_notification(request, notif_id):
    try:
        notification = Notification.objects.get(id=notif_id)
        notification.delete()
        return Response({'message': 'Notification deleted'})
    except Notification.DoesNotExist:
        return Response({'error': 'Notification not found'}, status=404)
```

#### Step 3: URL configuration
```python
# In core/urls.py
path('auth/admin/notifications/', get_all_notifications, name='admin_notifications'),
path('auth/admin/notifications/send/', send_system_notification, name='send_system_notification'),
path('auth/admin/notifications/<int:notif_id>/delete/', delete_notification, name='delete_admin_notification'),
```

#### Step 4: Add link to admin menu
```html
<!-- In profile.html, add to admin section -->
<a href="/auth/admin/notifications/" class="block w-full bg-pink-600 text-white py-3 rounded-lg font-semibold hover:bg-pink-700 transition text-center">
  <span class="material-icons-outlined align-middle mr-2">notifications</span>
  Notifications
</a>
```

#### Step 5: Testing
1. Login as admin
2. Navigate to `/auth/admin/notifications/`
3. Test sending notification to all users
4. Test sending notification to specific user
5. Verify notifications appear in list
6. Test delete functionality

---

### 5. Admin audit trail

**Files to Create**:
- `/home/sreelesh-p/MyAppsLatest/ClubExpenseSplit/core/models.py` (add AuditLog model)
- `/home/sreelesh-p/MyAppsLatest/ClubExpenseSplit/templates/admin/audit.html`

**Files to Modify**:
- Multiple files to add audit logging

**Implementation Steps**:

#### Step 1: Create AuditLog model
```python
# In core/models.py
class AuditLog(models.Model):
    ACTION_TYPES = [
        ('create', 'Created'),
        ('update', 'Updated'),
        ('delete', 'Deleted'),
        ('approve', 'Approved'),
        ('reject', 'Rejected'),
        ('login', 'Login'),
        ('logout', 'Logout'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=20, choices=ACTION_TYPES)
    model_type = models.CharField(max_length=50)  # 'User', 'Expense', 'Settlement', etc.
    object_id = models.PositiveIntegerField(null=True, blank=True)
    object_repr = models.CharField(max_length=200)
    description = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.user} {self.action} {self.model_type} at {self.timestamp}"
```

#### Step 2: Create audit logging decorator/utility
```python
# In core/utils.py
from functools import wraps
from django.utils import timezone
from .models import AuditLog

def log_action(action, model_type, description=None):
    def decorator(func):
        @wraps(func)
        def wrapper(request, *args, **kwargs):
            result = func(request, *args, **kwargs)
            
            if hasattr(request, 'user') and request.user.is_authenticated:
                object_id = None
                object_repr = ''
                
                # Try to get object info from response or context
                if hasattr(result, 'data') and 'id' in result.data:
                    object_id = result.data['id']
                    object_repr = str(result.data.get('name', ''))
                
                AuditLog.objects.create(
                    user=request.user,
                    action=action,
                    model_type=model_type,
                    object_id=object_id,
                    object_repr=object_repr or f"{model_type} object",
                    description=description or f"{action} {model_type}",
                    ip_address=get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', '')
                )
            
            return result
        return wrapper
    return decorator

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip
```

#### Step 3: Apply audit logging to admin views
```python
# In admin/views.py
from core.utils import log_action

@log_action('create', 'User', 'Created new user account')
def create_user(request):
    # Implementation
    
@log_action('delete', 'User', 'Deleted user account')
def delete_user(request, user_id):
    # Implementation
    
@log_action('approve', 'Expense', 'Approved expense')
def approve_expense(request, expense_id):
    # Implementation
```

#### Step 4: Create audit log viewer
```html
<!-- templates/admin/audit.html -->
{% extends 'base.html' %}
{% load static %}

{% block title %}Audit Log - Admin{% endblock %}

{% block content %}
{% include 'partials/header.html' with back_url="/dashboard/" %}

<div class="max-w-md mx-auto px-4 py-6 pb-24 bg-gray-100">
  <h2 class="text-xl font-semibold text-purple-600 mb-4">Audit Trail</h2>
  
  <!-- Filters -->
  <div class="glass-card mb-4">
    <div class="grid grid-cols-2 gap-2">
      <select id="action-filter" class="px-3 py-2 border rounded-lg text-sm">
        <option value="">All Actions</option>
        <option value="create">Create</option>
        <option value="update">Update</option>
        <option value="delete">Delete</option>
        <option value="approve">Approve</option>
        <option value="reject">Reject</option>
      </select>
      <select id="model-filter" class="px-3 py-2 border rounded-lg text-sm">
        <option value="">All Models</option>
        <option value="User">User</option>
        <option value="Expense">Expense</option>
        <option value="Settlement">Settlement</option>
      </select>
    </div>
    <input type="date" id="date-filter" class="w-full mt-2 px-3 py-2 border rounded-lg text-sm">
  </div>
  
  <!-- Audit Logs -->
  <div class="glass-card">
    <div id="audit-list">
      <!-- Logs will be loaded here -->
    </div>
  </div>
</div>

<script>
document.addEventListener('DOMContentLoaded', async function() {
  await checkAdminAccess();
  await loadAuditLogs();
});

document.getElementById('action-filter').addEventListener('change', loadAuditLogs);
document.getElementById('model-filter').addEventListener('change', loadAuditLogs);
document.getElementById('date-filter').addEventListener('change', loadAuditLogs);

async function loadAuditLogs() {
  try {
    const action = document.getElementById('action-filter').value;
    const model = document.getElementById('model-filter').value;
    const date = document.getElementById('date-filter').value;
    
    let url = '/auth/admin/audit/?';
    if (action) url += `action=${action}&`;
    if (model) url += `model=${model}&`;
    if (date) url += `date=${date}&`;
    
    const response = await api.get(url);
    const logs = response.data.results || response.data;
    
    const listContainer = document.getElementById('audit-list');
    
    if (logs.length === 0) {
      listContainer.innerHTML = '<p class="text-center text-gray-500 py-4">No audit logs found</p>';
      return;
    }
    
    listContainer.innerHTML = logs.map(log => `
      <div class="border-b pb-3 mb-3 last:border-b-0">
        <div class="flex justify-between items-start">
          <div class="flex-1">
            <div class="flex items-center gap-2 mb-1">
              <span class="px-2 py-1 text-xs rounded ${getActionColor(log.action)}">
                ${log.action.toUpperCase()}
              </span>
              <span class="text-xs text-gray-500">${log.model_type}</span>
            </div>
            <p class="font-medium">${log.description}</p>
            <p class="text-sm text-gray-600">${log.object_repr}</p>
            <div class="text-xs text-gray-400 mt-1">
              By: ${log.user_name} • 
              ${new Date(log.timestamp).toLocaleString()}
              ${log.ip_address ? `• IP: ${log.ip_address}` : ''}
            </div>
          </div>
        </div>
      </div>
    `).join('');
  } catch (error) {
    console.error('Failed to load audit logs:', error);
  }
}

function getActionColor(action) {
  const colors = {
    'create': 'bg-green-100 text-green-700',
    'update': 'bg-blue-100 text-blue-700',
    'delete': 'bg-red-100 text-red-700',
    'approve': 'bg-emerald-100 text-emerald-700',
    'reject': 'bg-orange-100 text-orange-700'
  };
  return colors[action] || 'bg-gray-100 text-gray-700';
}
</script>
{% endblock %}
```

#### Step 5: Backend API for audit logs
```python
# In core/views.py
@api_view(['GET'])
@permission_classes([IsAdminUser])
def get_audit_logs(request):
    logs = AuditLog.objects.all()
    
    # Apply filters
    action = request.GET.get('action')
    if action:
        logs = logs.filter(action=action)
    
    model = request.GET.get('model')
    if model:
        logs = logs.filter(model_type=model)
    
    date = request.GET.get('date')
    if date:
        logs = logs.filter(timestamp__date=date)
    
    data = []
    for log in logs:
        data.append({
            'id': log.id,
            'user_name': log.user.name if log.user else 'System',
            'action': log.action,
            'model_type': log.model_type,
            'object_repr': log.object_repr,
            'description': log.description,
            'ip_address': log.ip_address,
            'timestamp': log.timestamp
        })
    
    return Response({'results': data})
```

#### Step 6: Testing
1. Create/update/delete users as admin
2. Approve/reject expenses
3. Check audit log viewer
4. Verify all actions are logged
5. Test filters (action, model, date)

---

## LOW PRIORITY FEATURES

### 6. Backup/restore functionality

**Implementation Steps**:
1. Create backup API endpoint
2. Create restore API endpoint
3. Add backup/restore UI
4. Test backup and restore operations

### 7. Bulk operations

**Implementation Steps**:
1. Add checkboxes to expense lists
2. Create bulk approve/reject functions
3. Implement bulk API endpoints
4. Add confirmation dialogs

---

## TESTING GUIDELINES

For each implementation:

1. **Unit Tests**: Test individual API endpoints
2. **Integration Tests**: Test frontend-backend integration
3. **User Acceptance Tests**: Test complete workflows
4. **Permission Tests**: Verify admin-only access
5. **Error Handling**: Test error scenarios

## DEPLOYMENT CHECKLIST

Before deploying any changes:

1. [ ] All API endpoints are tested
2. [ ] Frontend integration works
3. [ ] Admin permissions are enforced
4. [ ] Error handling is in place
5. [ ] Database migrations are applied
6. [ ] Static files are collected
7. [ ] Browser compatibility is checked
