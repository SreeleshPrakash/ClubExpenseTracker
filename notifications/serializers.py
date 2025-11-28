from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    
    class Meta:
        model = Notification
        fields = [
            'id', 'type', 'type_display', 'title', 'message',
            'related_object_type', 'related_object_id',
            'is_read', 'created_at'
        ]
        read_only_fields = ['created_at']


class NotificationMarkReadSerializer(serializers.Serializer):
    is_read = serializers.BooleanField()

