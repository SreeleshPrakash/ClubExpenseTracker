from rest_framework import serializers
from .models import Configuration


class ConfigurationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Configuration
        fields = ['id', 'key', 'value', 'description', 'data_type', 'updated_at']
        read_only_fields = ['updated_at']


class ConfigurationListSerializer(serializers.Serializer):
    """Serializer for listing all configurations as key-value pairs"""
    water_expense_per_month = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    room_rent_amount = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    room_rent_date = serializers.DateField(required=False)
    room_rent_due_date = serializers.DateField(required=False)
    number_of_users = serializers.IntegerField(required=False)

