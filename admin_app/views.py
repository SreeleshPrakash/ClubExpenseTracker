from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.contrib.auth import get_user_model
from django.db.models import Q
from .models import Configuration
from .serializers import ConfigurationSerializer, ConfigurationListSerializer
from expenses.models import Expense, Settlement
from expenses.serializers import ExpenseSerializer, SettlementSerializer
from accounts.serializers import UserSerializer

User = get_user_model()


class AdminUserManagementViewSet(viewsets.ModelViewSet):
    """Admin-only user management"""
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if not self.request.user.is_admin:
            return User.objects.none()
        return User.objects.all().order_by('-date_joined')
    
    def get_permissions(self):
        """Only admins can access"""
        if not self.request.user.is_admin:
            return []
        return [IsAuthenticated()]
    
    def perform_create(self, serializer):
        """Create user with is_admin=False by default"""
        user = serializer.save(is_admin=False, is_active=True)
        return user


class AdminExpenseManagementView(APIView):
    """Admin expense management - view pending approvals"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        if not request.user.is_admin:
            return Response(
                {'detail': 'Only admins can access this endpoint.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get expenses pending edit approval
        pending_expenses = Expense.objects.filter(edit_status='requested').order_by('-edit_requested_at')
        
        serializer = ExpenseSerializer(pending_expenses, many=True, context={'request': request})
        return Response({
            'pending_approvals': serializer.data,
            'count': pending_expenses.count()
        })


class AdminSettlementManagementView(APIView):
    """Admin settlement management - view pending confirmations"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        if not request.user.is_admin:
            return Response(
                {'detail': 'Only admins can access this endpoint.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get settlements pending confirmation
        pending_settlements = Settlement.objects.filter(status='pending').order_by('-created_at')
        
        serializer = SettlementSerializer(pending_settlements, many=True, context={'request': request})
        return Response({
            'pending_confirmations': serializer.data,
            'count': pending_settlements.count()
        })


class ConfigurationViewSet(viewsets.ModelViewSet):
    """Configuration management (admin only)"""
    serializer_class = ConfigurationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if not self.request.user.is_admin:
            return Configuration.objects.none()
        return Configuration.objects.all()
    
    @action(detail=False, methods=['get', 'patch'])
    def settings(self, request):
        """Get or update all configuration settings"""
        if not request.user.is_admin:
            return Response(
                {'detail': 'Only admins can access this endpoint.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if request.method == 'GET':
            # Get all configurations as key-value pairs
            configs = Configuration.objects.all()
            data = {}
            for config in configs:
                # Convert value based on data_type
                if config.data_type == 'number':
                    try:
                        data[config.key] = float(config.value)
                    except ValueError:
                        data[config.key] = 0
                elif config.data_type == 'boolean':
                    data[config.key] = config.value.lower() == 'true'
                elif config.data_type == 'date':
                    data[config.key] = config.value
                else:
                    data[config.key] = config.value
            
            return Response(data)
        
        else:  # PATCH
            # Update configurations
            serializer = ConfigurationListSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            
            for key, value in serializer.validated_data.items():
                config, created = Configuration.objects.get_or_create(key=key)
                config.value = str(value)
                if key.startswith('room_rent') or key == 'water_expense_per_month':
                    config.data_type = 'number' if 'amount' in key or 'expense' in key else 'date'
                elif key == 'number_of_users':
                    config.data_type = 'number'
                else:
                    config.data_type = 'string'
                config.save()
            
            return Response({'detail': 'Configuration updated successfully'})

