from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse


def login_view(request):
    # If user already has token, redirect to dashboard
    return render(request, 'auth/login.html')


def dashboard_view(request):
    return render(request, 'dashboard/home.html')


def expenses_list_view(request):
    return render(request, 'expenses/list.html')


def expenses_add_view(request):
    return render(request, 'expenses/add.html')


def balance_summary_view(request):
    return render(request, 'balance/summary.html')


def balance_settle_view(request):
    return render(request, 'balance/settle.html')

def notifications_list_view(request):
    return render(request, 'notifications/list.html')

def admin_users_view(request):
    return render(request, 'admin/users.html')

def admin_user_add_view(request):
    return render(request, 'admin/user_add.html')

def admin_user_edit_view(request, user_id):
    return render(request, 'admin/user_edit.html')

def admin_expense_approvals_view(request):
    return render(request, 'admin/expense_approvals.html')

def admin_settlements_view(request):
    return render(request, 'admin/settlements.html')

def admin_categories_view(request):
    return render(request, 'admin/categories.html')

def admin_config_view(request):
    return render(request, 'admin/config.html')

def settlements_list_view(request):
    return render(request, 'settlements/list.html')

def bulk_settle_view(request):
    """Bulk settlement view"""
    return render(request, 'balance/bulk_settle.html')

def recurring_expenses_view(request):
    """Recurring expenses management view"""
    return render(request, 'expenses/recurring.html')

def reports_view(request):
    """Reports and analytics view"""
    return render(request, 'reports/index.html')

def admin_statistics_view(request):
    """Admin statistics dashboard view"""
    return render(request, 'admin/statistics.html')

def expenses_edit_view(request, expense_id):
    return render(request, 'expenses/edit.html')

def admin_electricity_bill_view(request):
    """Admin electricity bill management view"""
    return render(request, 'admin/electricity_bill.html')


def profile_view(request):
    return render(request, 'profile.html')


def health_check(request):
    return JsonResponse({'status': 'ok', 'service': 'ClubTrack API'})
