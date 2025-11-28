from django.contrib import admin
from .models import Category, Expense, ExpenseShare, ExpensePayer, Settlement


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon', 'color')


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('title', 'total_amount', 'created_by', 'category', 'date', 'split_type', 'edit_status', 'is_active', 'is_deleted')
    list_filter = ('category', 'split_type', 'date', 'edit_status', 'is_active', 'is_deleted')
    search_fields = ('title', 'notes')


@admin.register(ExpenseShare)
class ExpenseShareAdmin(admin.ModelAdmin):
    list_display = ('expense', 'member', 'share_amount', 'percentage')
    list_filter = ('expense', 'member')


@admin.register(ExpensePayer)
class ExpensePayerAdmin(admin.ModelAdmin):
    list_display = ('expense', 'user', 'amount')
    list_filter = ('expense', 'user')
    search_fields = ('expense__title', 'user__email', 'user__name')


@admin.register(Settlement)
class SettlementAdmin(admin.ModelAdmin):
    list_display = ('payer', 'receiver', 'amount', 'status', 'payment_mode', 'date')
    list_filter = ('status', 'payment_mode', 'date')
    search_fields = ('payer__email', 'receiver__email', 'notes')
