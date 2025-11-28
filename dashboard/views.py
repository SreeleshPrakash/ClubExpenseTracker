from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.contrib.auth import get_user_model
from django.db.models import Count, Sum, Q, Avg
from django.utils import timezone
from expenses.models import Expense, ExpenseShare, Category, Settlement
from recurring.models import RecurringRule
from datetime import date, timedelta, datetime
from decimal import Decimal
import openpyxl
from openpyxl.styles import Font, Alignment
from django.http import HttpResponse
from weasyprint import HTML
from django.template.loader import render_to_string
from collections import defaultdict

User = get_user_model()


class DashboardSummaryAPIView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        user = request.user
        today = date.today()
        month_start = today.replace(day=1)
        
        # Get expenses for current month
        month_expenses = Expense.objects.filter(
            date__gte=month_start,
            date__lte=today
        )
        
        # Calculate totals
        total_spend = sum(exp.total_amount for exp in month_expenses)
        
        user_shares = ExpenseShare.objects.filter(
            member=user,
            expense__date__gte=month_start,
            expense__date__lte=today
        )
        total_owed = sum(share.share_amount for share in user_shares)
        
        expenses_paid = Expense.objects.filter(
            paid_by=user,
            date__gte=month_start,
            date__lte=today
        )
        total_paid = sum(exp.total_amount for exp in expenses_paid)
        
        pending_dues = max(Decimal('0.00'), total_owed - total_paid)
        credit = max(Decimal('0.00'), total_paid - total_owed)
        
        # Recent expenses (last 3)
        recent_expenses = Expense.objects.filter(
            shares__member=user
        ).distinct().order_by('-date', '-created_at')[:3]
        
        recent_expenses_data = []
        for exp in recent_expenses:
            user_share = ExpenseShare.objects.filter(expense=exp, member=user).first()
            recent_expenses_data.append({
                'id': exp.id,
                'title': exp.title,
                'amount': float(exp.total_amount),
                'category_icon': exp.category.icon if exp.category else '💰',
                'date': exp.date.isoformat(),
                'paid_by': exp.paid_by.name or exp.paid_by.email,
                'user_share': float(user_share.share_amount) if user_share else 0
            })
        
        return Response({
            'total_spend': float(total_spend),
            'pending_dues': float(pending_dues),
            'credit': float(credit),
            'recent_expenses': recent_expenses_data
        })


class MonthlyReportAPIView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        year = int(request.query_params.get('year', date.today().year))
        month = int(request.query_params.get('month', date.today().month))
        
        month_start = date(year, month, 1)
        if month == 12:
            month_end = date(year + 1, 1, 1) - timedelta(days=1)
        else:
            month_end = date(year, month + 1, 1) - timedelta(days=1)
        
        expenses = Expense.objects.filter(
            date__gte=month_start,
            date__lte=month_end
        ).order_by('date')
        
        report_data = {
            'year': year,
            'month': month,
            'expenses': []
        }
        
        for exp in expenses:
            report_data['expenses'].append({
                'id': exp.id,
                'title': exp.title,
                'amount': float(exp.total_amount),
                'paid_by': exp.paid_by.name or exp.paid_by.email,
                'category': exp.category.name if exp.category else 'N/A',
                'date': exp.date.isoformat()
            })
        
        return Response(report_data)


class ExcelExportAPIView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        year = int(request.query_params.get('year', date.today().year))
        month = int(request.query_params.get('month', date.today().month))
        
        month_start = date(year, month, 1)
        if month == 12:
            month_end = date(year + 1, 1, 1) - timedelta(days=1)
        else:
            month_end = date(year, month + 1, 1) - timedelta(days=1)
        
        expenses = Expense.objects.filter(
            date__gte=month_start,
            date__lte=month_end
        ).order_by('date')
        
        # Create workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = f"Expenses_{year}_{month:02d}"
        
        # Headers
        headers = ['Date', 'Title', 'Amount', 'Paid By', 'Category', 'Split Type']
        ws.append(headers)
        
        # Style headers
        for cell in ws[1]:
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center')
        
        # Data
        for exp in expenses:
            ws.append([
                exp.date.strftime('%Y-%m-%d'),
                exp.title,
                float(exp.total_amount),
                exp.paid_by.name or exp.paid_by.email,
                exp.category.name if exp.category else 'N/A',
                exp.split_type
            ])
        
        # Response
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = f'attachment; filename=expenses_{year}_{month:02d}.xlsx'
        wb.save(response)
        return response


class PDFExportAPIView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        year = int(request.query_params.get('year', date.today().year))
        month = int(request.query_params.get('month', date.today().month))
        
        month_start = date(year, month, 1)
        if month == 12:
            month_end = date(year + 1, 1, 1) - timedelta(days=1)
        else:
            month_end = date(year, month + 1, 1) - timedelta(days=1)
        
        expenses = Expense.objects.filter(
            date__gte=month_start,
            date__lte=month_end
        ).order_by('date')
        
        context = {
            'year': year,
            'month': month,
            'expenses': expenses
        }
        
        html_string = render_to_string('reports/monthly_pdf.html', context)
        html = HTML(string=html_string)
        pdf = html.write_pdf()
        
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename=expenses_{year}_{month:02d}.pdf'
        return response


class AdminStatsAPIView(APIView):
    permission_classes = [IsAdminUser]
    
    def get(self, request):
        # Get date range from query params
        date_from = request.query_params.get('date_from')
        date_to = request.query_params.get('date_to')
        period = request.query_params.get('period', 'all')  # all, week, month, year
        
        # Build base querysets - start with all data
        expenses_qs = Expense.objects.all()
        settlements_qs = Settlement.objects.all()
        
        # If period is 'all' and no dates provided, show all-time stats
        # Otherwise apply date filters
        apply_date_filter = False
        date_from_obj = None
        date_to_obj = None
        
        if date_from and date_to:
            try:
                date_from_obj = datetime.strptime(date_from, '%Y-%m-%d').date()
                date_to_obj = datetime.strptime(date_to, '%Y-%m-%d').date()
                apply_date_filter = True
            except ValueError:
                pass
        elif period != 'all':
            # Auto-calculate date range based on period
            today = date.today()
            if period == 'week':
                date_from_obj = today - timedelta(days=7)
                date_to_obj = today
                apply_date_filter = True
            elif period == 'month':
                date_from_obj = today.replace(day=1)
                date_to_obj = today
                apply_date_filter = True
            elif period == 'year':
                date_from_obj = today.replace(month=1, day=1)
                date_to_obj = today
                apply_date_filter = True
        
        # Apply date filters only if we have valid dates
        if apply_date_filter and date_from_obj and date_to_obj:
            expenses_qs = expenses_qs.filter(date__gte=date_from_obj, date__lte=date_to_obj)
            settlements_qs = settlements_qs.filter(date__gte=date_from_obj, date__lte=date_to_obj)
        
        # If filtered queryset is empty and dates were provided, check if we should show all-time
        # For now, we'll show the filtered results (even if empty) to be consistent
        # Frontend can handle showing "No data in this range" message
        
        # Basic stats
        total_members = User.objects.filter(is_active=True).count()
        total_expenses_count = expenses_qs.count()
        total_amount = sum(exp.total_amount for exp in expenses_qs) or Decimal('0')
        
        # Categories used
        categories_used = Category.objects.filter(expense__in=expenses_qs).distinct().count()
        
        # Settlements
        settlements_count = settlements_qs.count()
        settlement_status = {
            'completed': settlements_qs.filter(status='confirmed').count(),
            'pending': settlements_qs.filter(status='pending').count(),
            'rejected': settlements_qs.filter(status='rejected').count()
        }
        
        # Category distribution
        category_data = expenses_qs.values('category__name').annotate(
            total=Sum('total_amount'),
            count=Count('id')
        ).order_by('-total')[:10]
        
        category_distribution = {
            'labels': [item['category__name'] or 'Uncategorized' for item in category_data],
            'data': [float(item['total'] or 0) for item in category_data]
        }
        
        # Category performance
        category_performance = []
        for item in category_data:
            percentage = (float(item['total'] or 0) / float(total_amount)) * 100 if total_amount > 0 else 0
            category_performance.append({
                'name': item['category__name'] or 'Uncategorized',
                'transaction_count': item['count'],
                'total': f"{float(item['total'] or 0):.2f}",
                'percentage': f"{percentage:.1f}"
            })
        
        # Top spenders
        top_spenders_data = expenses_qs.values('paid_by__name', 'paid_by__email').annotate(
            total=Sum('total_amount'),
            count=Count('id')
        ).order_by('-total')[:10]
        
        top_spenders = []
        for item in top_spenders_data:
            avg = float(item['total'] or 0) / item['count'] if item['count'] > 0 else 0
            top_spenders.append({
                'name': item['paid_by__name'] or item['paid_by__email'],
                'transaction_count': item['count'],
                'total': f"{float(item['total'] or 0):.2f}",
                'average': f"{avg:.2f}"
            })
        
        # Member activity
        member_expenses = expenses_qs.values('paid_by__name', 'paid_by__email').annotate(
            expense_count=Count('id'),
            total_amount=Sum('total_amount')
        ).order_by('-total_amount')[:10]
        
        member_activity = {
            'labels': [item['paid_by__name'] or item['paid_by__email'] for item in member_expenses],
            'expense_count': [item['expense_count'] for item in member_expenses],
            'total_amount': [float(item['total_amount'] or 0) for item in member_expenses]
        }
        
        # Member activity summary
        member_activity_summary = []
        for item in member_expenses:
            # Calculate days active (simplified - count unique expense dates)
            days_active = expenses_qs.filter(paid_by__email=item['paid_by__email']).values('date').distinct().count()
            member_activity_summary.append({
                'name': item['paid_by__name'] or item['paid_by__email'],
                'days_active': days_active,
                'total_spent': f"{float(item['total_amount'] or 0):.2f}",
                'expense_count': item['expense_count']
            })
        
        # Expense trends (daily for the period)
        if apply_date_filter and date_from_obj and date_to_obj:
            # Generate date range for trends using the already filtered queryset
            current_date = date_from_obj
            trend_labels = []
            trend_data = []
            
            # Limit to 30 days max for performance, aggregate for longer periods
            days_diff = (date_to_obj - date_from_obj).days
            if days_diff > 30:
                # For longer periods, aggregate by week
                current = date_from_obj
                while current <= date_to_obj:
                    week_end = min(current + timedelta(days=6), date_to_obj)
                    week_expenses = expenses_qs.filter(date__gte=current, date__lte=week_end)
                    week_total = sum(exp.total_amount for exp in week_expenses) or Decimal('0')
                    trend_labels.append(current.strftime('%b %d'))
                    trend_data.append(float(week_total))
                    current = week_end + timedelta(days=1)
            else:
                # Daily for short periods
                while current_date <= date_to_obj:
                    day_expenses = expenses_qs.filter(date=current_date)
                    day_total = sum(exp.total_amount for exp in day_expenses) or Decimal('0')
                    trend_labels.append(current_date.strftime('%b %d'))
                    trend_data.append(float(day_total))
                    current_date += timedelta(days=1)
            
            expense_trends = {
                'labels': trend_labels,
                'data': trend_data
            }
        elif not apply_date_filter:
            # For all-time, show monthly aggregation
            first_expense = Expense.objects.order_by('date').first()
            if first_expense:
                start_date = first_expense.date.replace(day=1)
                end_date = date.today()
                current = start_date
                trend_labels = []
                trend_data = []
                
                while current <= end_date:
                    if current.month == 12:
                        month_end = date(current.year + 1, 1, 1) - timedelta(days=1)
                    else:
                        month_end = date(current.year, current.month + 1, 1) - timedelta(days=1)
                    month_end = min(month_end, end_date)
                    month_expenses = Expense.objects.filter(date__gte=current, date__lte=month_end)
                    month_total = sum(exp.total_amount for exp in month_expenses) or Decimal('0')
                    trend_labels.append(current.strftime('%b %Y'))
                    trend_data.append(float(month_total))
                    if current.month == 12:
                        current = date(current.year + 1, 1, 1)
                    else:
                        current = date(current.year, current.month + 1, 1)
                
                expense_trends = {
                    'labels': trend_labels,
                    'data': trend_data
                }
            else:
                expense_trends = {'labels': [], 'data': []}
        else:
            expense_trends = {'labels': [], 'data': []}
        
        return Response({
            'total_members': total_members,
            'active_members': total_members,  # Same as total_members for now
            'total_expenses': float(total_amount),  # Amount as number for frontend formatting
            'total_expenses_count': total_expenses_count,  # Count
            'total_amount': float(total_amount),
            'categories_used': categories_used,
            'settlements_count': settlements_count,
            'upcoming_recurring': RecurringRule.objects.filter(
                is_active=True,
                next_due_date__gte=date.today()
            ).count(),
            'expense_trends': expense_trends,
            'category_distribution': category_distribution,
            'member_activity': member_activity,
            'settlement_status': settlement_status,
            'top_spenders': top_spenders,
            'category_performance': category_performance,
            'member_activity_summary': member_activity_summary,
            # Trends (simplified - can be enhanced later)
            'expenses_trend': '+0%',
            'members_trend': '+0%',
            'categories_trend': '+0%',
            'settlements_trend': '+0%'
        })
