from rest_framework import serializers
from .models import RecurringRule, WaterRotation, RecurringLog, ElectricityBill, RecurringPaymentMember
from expenses.models import Category, Expense, ExpenseShare
from accounts.serializers import UserSerializer


class RecurringPaymentMemberSerializer(serializers.ModelSerializer):
    member_name = serializers.CharField(source='member.name', read_only=True)
    member_email = serializers.CharField(source='member.email', read_only=True)
    
    class Meta:
        model = RecurringPaymentMember
        fields = ['id', 'member', 'member_name', 'member_email', 'created_at']
        read_only_fields = ['created_at']


class RecurringRuleSerializer(serializers.ModelSerializer):
    days_until_due = serializers.SerializerMethodField()
    fixed_members = RecurringPaymentMemberSerializer(source='payment_members', many=True, read_only=True)
    fixed_member_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        help_text='List of member IDs for fixed person payment type'
    )
    
    class Meta:
        model = RecurringRule
        fields = [
            'id', 'title', 'type', 'amount', 'frequency', 'frequency_count',
            'next_due_date', 'end_date', 'weekly_day', 'monthly_date',
            'payment_type', 'rotation_member_count', 'fixed_members', 'fixed_member_ids',
            'split_equal', 'is_active', 'days_until_due', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_days_until_due(self, obj):
        from datetime import date
        today = date.today()
        delta = obj.next_due_date - today
        return delta.days
    
    def create(self, validated_data):
        fixed_member_ids = validated_data.pop('fixed_member_ids', [])
        rule = RecurringRule.objects.create(**validated_data)
        
        # Create payment members if fixed_person payment type
        if rule.payment_type == 'fixed_person' and fixed_member_ids:
            for member_id in fixed_member_ids:
                from django.contrib.auth import get_user_model
                User = get_user_model()
                try:
                    member = User.objects.get(id=member_id)
                    RecurringPaymentMember.objects.create(rule=rule, member=member)
                except User.DoesNotExist:
                    pass
        
        return rule
    
    def update(self, instance, validated_data):
        fixed_member_ids = validated_data.pop('fixed_member_ids', None)
        
        # Update basic fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Update payment members if provided
        if fixed_member_ids is not None:
            # Clear existing members
            RecurringPaymentMember.objects.filter(rule=instance).delete()
            
            # Add new members if fixed_person payment type
            if instance.payment_type == 'fixed_person' and fixed_member_ids:
                from django.contrib.auth import get_user_model
                User = get_user_model()
                for member_id in fixed_member_ids:
                    try:
                        member = User.objects.get(id=member_id)
                        RecurringPaymentMember.objects.create(rule=instance, member=member)
                    except User.DoesNotExist:
                        pass
        
        return instance


class WaterRotationSerializer(serializers.ModelSerializer):
    assigned_member_name = serializers.CharField(source='assigned_member.name', read_only=True)
    assigned_member_email = serializers.CharField(source='assigned_member.email', read_only=True)
    rule_title = serializers.CharField(source='rule.title', read_only=True)
    
    class Meta:
        model = WaterRotation
        fields = [
            'id', 'rule', 'rule_title', 'assigned_member', 'assigned_member_name',
            'assigned_member_email', 'due_date', 'status', 'completed_at', 'created_at'
        ]
        read_only_fields = ['created_at']


class RecurringLogSerializer(serializers.ModelSerializer):
    rule_title = serializers.CharField(source='rule.title', read_only=True)
    
    class Meta:
        model = RecurringLog
        fields = ['id', 'rule', 'rule_title', 'expense', 'generated_at', 'success', 'error_message']
        read_only_fields = ['generated_at']


class ElectricityBillSerializer(serializers.ModelSerializer):
    entered_by_name = serializers.CharField(source='entered_by.name', read_only=True)
    entered_by_email = serializers.CharField(source='entered_by.email', read_only=True)
    expense_id = serializers.IntegerField(source='expense.id', read_only=True)
    
    class Meta:
        model = ElectricityBill
        fields = [
            'id', 'period_start_date', 'period_end_date', 'total_amount', 'status',
            'entered_by', 'entered_by_name', 'entered_by_email', 'entered_at',
            'processed_at', 'expense', 'expense_id', 'created_at', 'updated_at'
        ]
        read_only_fields = ['status', 'entered_by', 'entered_at', 'processed_at', 'expense', 'created_at', 'updated_at']

