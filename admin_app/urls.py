from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    AdminUserManagementViewSet, AdminExpenseManagementView,
    AdminSettlementManagementView, ConfigurationViewSet
)

router = DefaultRouter()
router.register(r'users', AdminUserManagementViewSet, basename='admin-user')
router.register(r'config', ConfigurationViewSet, basename='config')

urlpatterns = [
    path('', include(router.urls)),
    path('expenses/pending_approvals/', AdminExpenseManagementView.as_view(), name='admin-expense-approvals'),
    path('settlements/pending_confirmations/', AdminSettlementManagementView.as_view(), name='admin-settlement-confirmations'),
]

