from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    RecurringRuleViewSet, UpcomingRecurringAPIView, TriggerRecurringAPIView, 
    WaterDutyAPIView, ElectricityBillEnterAPIView, ElectricityBillHistoryAPIView,
    ElectricityBillPendingAPIView
)

router = DefaultRouter()
router.register(r'rules', RecurringRuleViewSet, basename='recurring-rule')

urlpatterns = [
    path('', include(router.urls)),
    path('upcoming/', UpcomingRecurringAPIView.as_view(), name='upcoming-recurring'),
    path('trigger/', TriggerRecurringAPIView.as_view(), name='trigger-recurring'),
    path('water-duty/', WaterDutyAPIView.as_view(), name='water-duty'),
    path('electricity/enter/', ElectricityBillEnterAPIView.as_view(), name='electricity-enter'),
    path('electricity/history/', ElectricityBillHistoryAPIView.as_view(), name='electricity-history'),
    path('electricity/pending/', ElectricityBillPendingAPIView.as_view(), name='electricity-pending'),
]

