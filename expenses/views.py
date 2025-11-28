from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from decimal import Decimal
from .models import Category, Expense, ExpenseShare, Settlement
from .serializers import CategorySerializer, ExpenseSerializer, SettlementSerializer


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]


class ExpenseViewSet(viewsets.ModelViewSet):
    serializer_class = ExpenseSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'date', 'created_by', 'split_type']
    search_fields = ['title', 'notes']
    ordering_fields = ['date', 'created_at', 'total_amount']
    ordering = ['-date', '-created_at']
    
    def get_queryset(self):
        user = self.request.user
        queryset = Expense.objects.filter(is_deleted=False, is_active=True)
        
        # Only exclude edited expenses from list views, not detail views
        if self.action == 'list':
            queryset = queryset.exclude(edit_status='edited')
        
        # Filter by date range if provided
        date_from = self.request.query_params.get('date_from', None)
        date_to = self.request.query_params.get('date_to', None)
        if date_from:
            queryset = queryset.filter(date__gte=date_from)
        if date_to:
            queryset = queryset.filter(date__lte=date_to)
        
        # Filter by member (expenses where member is involved)
        member_id = self.request.query_params.get('member', None)
        if member_id:
            queryset = queryset.filter(
                Q(shares__member_id=member_id) |
                Q(payers__user_id=member_id)
            ).distinct()
        
        return queryset
    
    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated()]
        return super().get_permissions()
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        
        # Check if edit is approved (unless admin)
        if not request.user.is_admin:
            if instance.edit_status != 'approved':
                return Response(
                    {'detail': 'Expense edit must be approved by admin before you can edit it.'},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            # Check permissions: only created_by can edit
            if instance.created_by != request.user:
                return Response(
                    {'detail': 'You do not have permission to edit this expense.'},
                    status=status.HTTP_403_FORBIDDEN
                )
        
        # Mark as edited after successful update
        if instance.edit_status == 'approved':
            instance.edit_status = 'edited'
            instance.edit_approved_by = None
            instance.edit_approved_at = None
            instance.save()
        
        return super().update(request, *args, **kwargs)
    
    @action(detail=True, methods=['post'])
    def request_edit(self, request, pk=None):
        """Request permission to edit an expense"""
        expense = self.get_object()
        
        # Check if user is the creator
        if expense.created_by != request.user:
            return Response(
                {'detail': 'Only the expense creator can request to edit.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if already requested
        if expense.edit_status == 'requested':
            return Response(
                {'detail': 'Edit request is already pending approval.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create edit request
        from django.utils import timezone
        expense.edit_status = 'requested'
        expense.edit_requested_by = request.user
        expense.edit_requested_at = timezone.now()
        expense.save()
        
        # Notify admins
        from notifications.utils import notify_expense_edit_requested
        notify_expense_edit_requested(expense)
        
        return Response({
            'detail': 'Edit request submitted. Waiting for admin approval.',
            'edit_status': expense.edit_status
        })
    
    @action(detail=True, methods=['post'])
    def approve_edit(self, request, pk=None):
        """Admin approve or reject edit request"""
        if not request.user.is_admin:
            return Response(
                {'detail': 'Only admins can approve edit requests.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        expense = self.get_object()
        
        if expense.edit_status != 'requested':
            return Response(
                {'detail': 'No pending edit request for this expense.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        action = request.data.get('action', 'approve')  # 'approve' or 'reject'
        from django.utils import timezone
        
        # Find and delete the original request notification for all admins
        from notifications.models import Notification
        Notification.objects.filter(
            type='expense_approval_request',
            related_object_id=expense.id,
            related_object_type='expense'
        ).delete()

        if action == 'approve':
            expense.edit_status = 'approved'
            expense.edit_approved_by = request.user
            expense.edit_approved_at = timezone.now()
            expense.save()
            
            # Notify user
            from notifications.utils import notify_expense_edit_approved
            notify_expense_edit_approved(expense)
            
            return Response({
                'detail': 'Edit request approved.',
                'edit_status': expense.edit_status
            })
        else:
            expense.edit_status = 'rejected'
            expense.save()
            
            # Notify user
            from notifications.utils import notify_expense_edit_rejected
            notify_expense_edit_rejected(expense)
            
            return Response({
                'detail': 'Edit request rejected.',
                'edit_status': expense.edit_status
            })
    
    @action(detail=True, methods=['post'])
    def resubmit_edit(self, request, pk=None):
        """Resubmit a rejected edit request"""
        expense = self.get_object()
        
        # Check if user is the creator
        if expense.created_by != request.user:
            return Response(
                {'detail': 'Only the expense creator can resubmit edit requests.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if status is rejected
        if expense.edit_status != 'rejected':
            return Response(
                {'detail': 'Only rejected edit requests can be resubmitted.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Reset to requested status
        from django.utils import timezone
        expense.edit_status = 'requested'
        expense.edit_requested_by = request.user
        expense.edit_requested_at = timezone.now()
        expense.save()
        
        # Notify all admins again
        from notifications.utils import notify_expense_edit_requested
        notify_expense_edit_requested(expense)
        
        return Response({
            'detail': 'Edit request resubmitted successfully. Waiting for admin approval.',
            'edit_status': expense.edit_status
        })

    
    @action(detail=True, methods=['get'])
    def edit_status(self, request, pk=None):
        """Get edit approval status"""
        expense = self.get_object()
        return Response({
            'edit_status': expense.edit_status,
            'edit_status_display': expense.get_edit_status_display(),
            'edit_requested_by': expense.edit_requested_by.email if expense.edit_requested_by else None,
            'edit_requested_at': expense.edit_requested_at,
            'edit_approved_by': expense.edit_approved_by.email if expense.edit_approved_by else None,
            'edit_approved_at': expense.edit_approved_at,
        })
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        
        # Check permissions: only created_by or admin can delete
        if instance.created_by != request.user and not request.user.is_admin:
            return Response(
                {'detail': 'You do not have permission to delete this expense.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        return super().destroy(request, *args, **kwargs)


class SettlementViewSet(viewsets.ModelViewSet):
    serializer_class = SettlementSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['payer', 'receiver', 'date']
    ordering = ['-created_at']
    
    def get_queryset(self):
        user = self.request.user
        return Settlement.objects.filter(
            Q(payer=user) | Q(receiver=user)
        )
    
    def perform_create(self, serializer):
        settlement = serializer.save(status='pending')
        # Notify receiver
        from notifications.utils import notify_settlement_request
        notify_settlement_request(settlement)
        # Balance recalculation happens via signals (but only for confirmed settlements)
        return settlement
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    @action(detail=True, methods=['post'])
    def confirm(self, request, pk=None):
        """Receiver confirm settlement"""
        settlement = self.get_object()
        
        # Check if user is the receiver
        if settlement.receiver != request.user:
            return Response(
                {'detail': 'Only the receiver can confirm this settlement.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if settlement.status != 'pending':
            return Response(
                {'detail': f'Settlement is already {settlement.status}.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        from django.utils import timezone
        settlement.status = 'confirmed'
        settlement.confirmed_by = request.user
        settlement.confirmed_at = timezone.now()
        settlement.save()
        
        # Recalculate balances (only confirmed settlements affect balances)
        from .signals import recalculate_balances
        recalculate_balances()
        
        # Notify payer
        from notifications.utils import notify_settlement_confirmed
        notify_settlement_confirmed(settlement)
        
        return Response({
            'detail': 'Settlement confirmed successfully.',
            'status': settlement.status
        })
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Receiver reject settlement"""
        settlement = self.get_object()
        
        if settlement.receiver != request.user:
            return Response(
                {'detail': 'Only the receiver can reject this settlement.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if settlement.status != 'pending':
            return Response(
                {'detail': f'Settlement is already {settlement.status}.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        settlement.status = 'rejected'
        settlement.save()
        
        # Notify payer
        from notifications.utils import notify_settlement_rejected
        notify_settlement_rejected(settlement)
        
        return Response({
            'detail': 'Settlement rejected.',
            'status': settlement.status
        })
    
    @action(detail=True, methods=['post'])
    def resubmit(self, request, pk=None):
        """Resubmit a rejected settlement with optional modifications"""
        settlement = self.get_object()
        
        # Check if user is the payer
        if settlement.payer != request.user:
            return Response(
                {'detail': 'Only the payer can resubmit this settlement.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if status is rejected
        if settlement.status != 'rejected':
            return Response(
                {'detail': 'Only rejected settlements can be resubmitted.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update fields if provided
        amount = request.data.get('amount')
        payment_mode = request.data.get('payment_mode')
        notes = request.data.get('notes')
        
        if amount:
            settlement.amount = Decimal(str(amount))
        
        if payment_mode:
            if payment_mode not in ['cash', 'bank']:
                return Response(
                    {'detail': 'Invalid payment_mode. Must be "cash" or "bank".'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            settlement.payment_mode = payment_mode
        
        if notes:
            settlement.notes = notes
        
        # Handle transaction slip if provided
        if 'transaction_slip' in request.FILES:
            settlement.transaction_slip = request.FILES['transaction_slip']
        
        # Reset to pending status
        settlement.status = 'pending'
        settlement.confirmed_by = None
        settlement.confirmed_at = None
        settlement.save()
        
        # Notify receiver again
        from notifications.utils import notify_settlement_request
        notify_settlement_request(settlement)
        
        return Response({
            'detail': 'Settlement resubmitted successfully. Waiting for receiver confirmation.',
            'status': settlement.status,
            'amount': float(settlement.amount),
            'payment_mode': settlement.payment_mode
        })

    
    @action(detail=False, methods=['post'])
    def bulk(self, request):
        """Create bulk settlement for multiple expenses"""
        expense_ids = request.data.get('expense_ids', [])
        receiver_id = request.data.get('receiver')
        payment_mode = request.data.get('payment_mode', 'cash')
        notes = request.data.get('notes', '')
        transaction_slip = request.data.get('transaction_slip')
        
        if not expense_ids or not receiver_id:
            return Response(
                {'detail': 'expense_ids and receiver are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        try:
            receiver = User.objects.get(id=receiver_id)
        except User.DoesNotExist:
            return Response(
                {'detail': 'Receiver not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Calculate total amount from expenses
        expenses = Expense.objects.filter(id__in=expense_ids, shares__member=receiver).distinct()
        total_amount = Decimal('0.00')
        
        for expense in expenses:
            share = expense.shares.filter(member=receiver).first()
            if share:
                total_amount += share.share_amount
        
        if total_amount == 0:
            return Response(
                {'detail': 'No valid expenses found for this receiver.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create settlement
        settlement_data = {
            'payer': request.user.id,
            'receiver': receiver_id,
            'amount': total_amount,
            'payment_mode': payment_mode,
            'notes': notes,
            'status': 'pending'
        }
        
        serializer = self.get_serializer(data=settlement_data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        settlement = serializer.save()
        
        # Handle transaction slip if provided (for bulk settlements)
        if 'transaction_slip' in request.FILES and payment_mode == 'bank':
            settlement.transaction_slip = request.FILES['transaction_slip']
            settlement.save()
        
        # Notify receiver
        from notifications.utils import notify_settlement_request
        notify_settlement_request(settlement)
        
        return Response({
            'detail': 'Bulk settlement created successfully.',
            'settlement': serializer.data,
            'expense_count': len(expense_ids),
            'total_amount': float(total_amount)
        }, status=status.HTTP_201_CREATED)


from rest_framework.views import APIView
from django.contrib.auth import get_user_model

User = get_user_model()


class BalanceSummaryAPIView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        user = request.user
        
        # Calculate totals - use ExpensePayer
        from .models import ExpensePayer
        expenses_contributed = ExpensePayer.objects.filter(user=user)
        total_spend = sum(payer.amount for payer in expenses_contributed) or Decimal('0.00')
        
        user_shares = ExpenseShare.objects.filter(member=user)
        total_owed = sum(share.share_amount for share in user_shares) or Decimal('0.00')
        
        # Pending dues (what user owes)
        pending_dues = max(Decimal('0.00'), total_owed - total_spend + (user.balance or Decimal('0.00')))
        
        # Credit (what user is owed)
        credit = max(Decimal('0.00'), total_spend - total_owed - (user.balance or Decimal('0.00')))
        
        # Simplified debts
        simplified_debts = []
        all_users = User.objects.exclude(id=user.id)
        
        for other_user in all_users:
            # Calculate net amount using ExpensePayer
            from .models import ExpensePayer
            expenses_user_paid = Expense.objects.filter(
                payers__user=user,
                shares__member=other_user
            ).distinct()
            
            expenses_other_paid = Expense.objects.filter(
                payers__user=other_user,
                shares__member=user
            ).distinct()
            
            amount_owed_to_other = Decimal('0.00')
            for exp in expenses_user_paid:
                for share in exp.shares.filter(member=other_user):
                    amount_owed_to_other += share.share_amount
            
            amount_owed_from_other = Decimal('0.00')
            for exp in expenses_other_paid:
                for share in exp.shares.filter(member=user):
                    amount_owed_from_other += share.share_amount
            
            net_amount = amount_owed_from_other - amount_owed_to_other
            
            if net_amount != 0:
                simplified_debts.append({
                    'user_id': other_user.id,
                    'user_name': other_user.name or other_user.email,
                    'user_email': other_user.email,
                    'amount': float(abs(net_amount)),
                    'type': 'owed' if net_amount > 0 else 'owes'
                })
        
        return Response({
            'total_spend': float(total_spend),
            'pending_dues': float(pending_dues),
            'credit': float(credit),
            'net_balance': float(user.balance),
            'simplified_debts': simplified_debts
        })
