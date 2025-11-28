from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.views import APIView
from django.utils import timezone
from datetime import date, timedelta
from decimal import Decimal
from .models import RecurringRule, WaterRotation, RecurringLog, ElectricityBill
from .serializers import RecurringRuleSerializer, WaterRotationSerializer, RecurringLogSerializer, ElectricityBillSerializer
from expenses.models import Category, Expense, ExpenseShare
from django.contrib.auth import get_user_model
from .electricity_utils import process_electricity_bill, get_current_electricity_period, check_and_create_electricity_notification

User = get_user_model()


class RecurringRuleViewSet(viewsets.ModelViewSet):
    serializer_class = RecurringRuleSerializer
    permission_classes = [IsAdminUser]
    
    def get_queryset(self):
        return RecurringRule.objects.filter(is_active=True).exclude(type='electricity').order_by('next_due_date')


class UpcomingRecurringAPIView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        today = date.today()
        upcoming_rules = RecurringRule.objects.filter(
            is_active=True,
            next_due_date__gte=today
        ).exclude(type='electricity').order_by('next_due_date')[:3]
        
        serializer = RecurringRuleSerializer(upcoming_rules, many=True)
        return Response(serializer.data)


class TriggerRecurringAPIView(APIView):
    permission_classes = [IsAdminUser]
    
    def post(self, request):
        from recurring.utils import generate_recurring_expenses
        result = generate_recurring_expenses()
        return Response(result)


class WaterDutyAPIView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        water_rules = RecurringRule.objects.filter(type='water', is_active=True)
        rotations = WaterRotation.objects.filter(
            rule__in=water_rules,
            due_date__gte=date.today()
        ).order_by('due_date')[:5]
        
        serializer = WaterRotationSerializer(rotations, many=True)
        return Response(serializer.data)


class ElectricityBillEnterAPIView(APIView):
    """API endpoint for admin to enter electricity bill amount"""
    permission_classes = [IsAdminUser]
    
    def post(self, request):
        amount = request.data.get('amount')
        period_start_date = request.data.get('period_start_date')
        period_end_date = request.data.get('period_end_date')
        
        if not amount:
            return Response(
                {'error': 'Amount is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            amount = Decimal(str(amount))
            if amount <= 0:
                return Response(
                    {'error': 'Amount must be greater than 0'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except (ValueError, TypeError):
            return Response(
                {'error': 'Invalid amount format'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Parse dates if provided
        period_start = None
        period_end = None
        if period_start_date and period_end_date:
            try:
                period_start = date.fromisoformat(period_start_date)
                period_end = date.fromisoformat(period_end_date)
            except ValueError:
                return Response(
                    {'error': 'Invalid date format. Use YYYY-MM-DD'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        try:
            result = process_electricity_bill(
                amount=float(amount),
                admin_user=request.user,
                period_start_date=period_start,
                period_end_date=period_end
            )
            
            # Get the electricity bill
            electricity_bill = ElectricityBill.objects.get(id=result['electricity_bill_id'])
            serializer = ElectricityBillSerializer(electricity_bill)
            
            return Response({
                'success': True,
                'message': 'Electricity bill processed successfully',
                'electricity_bill': serializer.data,
                'expense_id': result['expense_id'],
                'split_amount': result['split_amount'],
                'members_count': result['members_count'],
                'notifications_sent': result['notifications_sent']
            }, status=status.HTTP_201_CREATED)
            
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {'error': f'An error occurred: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ElectricityBillHistoryAPIView(APIView):
    """API endpoint to get electricity bill history"""
    permission_classes = [IsAdminUser]
    
    def get(self, request):
        bills = ElectricityBill.objects.all().order_by('-period_start_date')
        serializer = ElectricityBillSerializer(bills, many=True)
        return Response(serializer.data)


class ElectricityBillPendingAPIView(APIView):
    """API endpoint to get pending electricity bill notification"""
    permission_classes = [IsAdminUser]
    
    def get(self, request):
        from notifications.models import Notification
        
        # Get pending electricity bills
        pending_bills = ElectricityBill.objects.filter(status='pending').order_by('-period_start_date')
        
        if not pending_bills.exists():
            return Response({
                'has_pending': False,
                'message': 'No pending electricity bills'
            })
        
        # Get notifications for pending bills
        notifications = Notification.objects.filter(
            type='electricity_bill_entry_reminder',
            electricity_bill__in=pending_bills,
            is_read=False
        ).order_by('-created_at')
        
        result = {
            'has_pending': True,
            'pending_bills': []
        }
        
        for bill in pending_bills:
            bill_notifications = notifications.filter(electricity_bill=bill)
            bill_data = ElectricityBillSerializer(bill).data
            bill_data['notifications'] = [
                {
                    'id': notif.id,
                    'title': notif.title,
                    'message': notif.message,
                    'created_at': notif.created_at
                }
                for notif in bill_notifications
            ]
            result['pending_bills'].append(bill_data)
        
        return Response(result)
