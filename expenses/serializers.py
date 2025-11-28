from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Category, Expense, ExpenseShare, ExpensePayer, Settlement

User = get_user_model()


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'icon', 'color']


class ExpensePayerSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    user_name = serializers.CharField(source='user.name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = ExpensePayer
        fields = ['id', 'user', 'user_name', 'user_email', 'amount']


class ExpenseShareSerializer(serializers.ModelSerializer):
    member = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    member_name = serializers.CharField(source='member.name', read_only=True)
    member_email = serializers.CharField(source='member.email', read_only=True)
    
    class Meta:
        model = ExpenseShare
        fields = ['id', 'member', 'member_name', 'member_email', 'share_amount', 'percentage']


class ExpenseSerializer(serializers.ModelSerializer):
    shares = ExpenseShareSerializer(many=True, required=False)
    payers = ExpensePayerSerializer(many=True, required=False)
    created_by_name = serializers.CharField(source='created_by.name', read_only=True)
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_icon = serializers.CharField(source='category.icon', read_only=True)
    edit_status_display = serializers.CharField(source='get_edit_status_display', read_only=True)
    
    class Meta:
        model = Expense
        fields = [
            'id', 'title', 'total_amount', 'created_by', 'created_by_name', 'created_by_email',
            'category', 'category_name', 'category_icon', 'date', 'split_type', 'notes',
            'shares', 'payers', 'edit_status', 'edit_status_display', 'edit_requested_by',
            'edit_requested_at', 'edit_approved_by', 'edit_approved_at',
            'is_deleted', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'edit_status', 'edit_requested_by',
                           'edit_requested_at', 'edit_approved_by', 'edit_approved_at', 'created_by',
                           'is_deleted', 'is_active']
    
    def validate(self, data):
        shares = self.initial_data.get('shares', [])
        payers = self.initial_data.get('payers', [])
        split_type = data.get('split_type', 'equal')
        total_amount = data.get('total_amount')
        
        # Validate payers - total paid amount should equal expense amount
        if payers:
            total_paid = sum(float(payer.get('amount', 0)) for payer in payers)
            if abs(total_paid - float(total_amount)) > 0.01:
                raise serializers.ValidationError({
                    'payers': f'Total paid amount (₹{total_paid:.2f}) must equal expense amount (₹{total_amount})'
                })
        else:
            raise serializers.ValidationError({
                'payers': 'At least one payer is required'
            })
        
        if split_type == 'percentage':
            total_percentage = sum(float(share.get('percentage', 0)) for share in shares)
            if abs(total_percentage - 100.0) > 0.01:
                raise serializers.ValidationError({
                    'shares': 'Total percentage must equal 100%'
                })
        
        if split_type in ['percentage', 'custom']:
            total_shares = sum(float(share.get('share_amount', 0)) for share in shares)
            if abs(total_shares - float(total_amount)) > 0.01:
                raise serializers.ValidationError({
                    'shares': f'Total share amount must equal expense amount (₹{total_amount})'
                })
        
        return data
    
    def create(self, validated_data):
        shares_data = validated_data.pop('shares', [])
        payers_data = validated_data.pop('payers', [])
        
        expense = Expense.objects.create(**validated_data)
        
        # Create payers
        for payer_data in payers_data:
            ExpensePayer.objects.create(
                expense=expense,
                user=payer_data['user'],
                amount=payer_data['amount']
            )
        
        # Handle equal split
        if expense.split_type == 'equal' and shares_data:
            member_count = len(shares_data)
            if member_count > 0:
                share_amount = expense.total_amount / member_count
                for share_data in shares_data:
                    ExpenseShare.objects.create(
                        expense=expense,
                        member=share_data['member'],
                        share_amount=share_amount
                    )
        else:
            # Handle percentage or custom split
            for share_data in shares_data:
                ExpenseShare.objects.create(
                    expense=expense,
                    member=share_data['member'],
                    share_amount=share_data['share_amount'],
                    percentage=share_data.get('percentage')
                )
        
        return expense
    
    def update(self, instance, validated_data):
        shares_data = validated_data.pop('shares', None)
        payers_data = validated_data.pop('payers', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        if payers_data is not None:
            # Delete existing payers
            instance.payers.all().delete()
            
            # Create new payers
            for payer_data in payers_data:
                ExpensePayer.objects.create(
                    expense=instance,
                    user=payer_data['user'],
                    amount=payer_data['amount']
                )
        
        if shares_data is not None:
            # Delete existing shares
            instance.shares.all().delete()
            
            # Create new shares
            if instance.split_type == 'equal' and shares_data:
                member_count = len(shares_data)
                if member_count > 0:
                    share_amount = instance.total_amount / member_count
                    for share_data in shares_data:
                        ExpenseShare.objects.create(
                            expense=instance,
                            member=share_data['member'],
                            share_amount=share_amount
                        )
            else:
                for share_data in shares_data:
                    ExpenseShare.objects.create(
                        expense=instance,
                        member=share_data['member'],
                        share_amount=share_data['share_amount'],
                        percentage=share_data.get('percentage')
                    )
        
        return instance


class SettlementSerializer(serializers.ModelSerializer):
    payer_name = serializers.CharField(source='payer.name', read_only=True)
    payer_email = serializers.CharField(source='payer.email', read_only=True)
    receiver_name = serializers.CharField(source='receiver.name', read_only=True)
    receiver_email = serializers.CharField(source='receiver.email', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_mode_display = serializers.CharField(source='get_payment_mode_display', read_only=True)
    transaction_slip_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Settlement
        fields = [
            'id', 'payer', 'payer_name', 'payer_email', 'receiver', 'receiver_name',
            'receiver_email', 'amount', 'date', 'notes', 'status', 'status_display',
            'payment_mode', 'payment_mode_display', 'transaction_slip', 'transaction_slip_url',
            'confirmed_by', 'confirmed_at', 'bulk_group_id', 'created_at'
        ]
        read_only_fields = ['date', 'created_at', 'status', 'confirmed_by', 'confirmed_at']
    
    def get_transaction_slip_url(self, obj):
        if obj.transaction_slip:
            request = self.context.get('request')
            if request:
                try:
                    return request.build_absolute_uri(obj.transaction_slip.url)
                except:
                    return None
        return None

