from django.contrib import admin
from .models import RecurringRule, WaterRotation, RecurringLog


@admin.register(RecurringRule)
class RecurringRuleAdmin(admin.ModelAdmin):
    list_display = ('title', 'type', 'amount', 'frequency', 'next_due_date', 'is_active')
    list_filter = ('type', 'frequency', 'is_active')
    search_fields = ('title',)


@admin.register(WaterRotation)
class WaterRotationAdmin(admin.ModelAdmin):
    list_display = ('rule', 'assigned_member', 'due_date', 'status')
    list_filter = ('status', 'due_date')
    search_fields = ('rule__title', 'assigned_member__email')


@admin.register(RecurringLog)
class RecurringLogAdmin(admin.ModelAdmin):
    list_display = ('rule', 'expense', 'generated_at', 'success')
    list_filter = ('success', 'generated_at')
    readonly_fields = ['generated_at']
