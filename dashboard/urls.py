from django.urls import path
from .views import (
    DashboardSummaryAPIView, MonthlyReportAPIView,
    ExcelExportAPIView, PDFExportAPIView, AdminStatsAPIView
)

urlpatterns = [
    path('summary/', DashboardSummaryAPIView.as_view(), name='dashboard-summary'),
    path('reports/monthly/', MonthlyReportAPIView.as_view(), name='monthly-report'),
    path('reports/excel/', ExcelExportAPIView.as_view(), name='excel-export'),
    path('reports/pdf/', PDFExportAPIView.as_view(), name='pdf-export'),
    path('admin/stats/', AdminStatsAPIView.as_view(), name='admin-stats'),
]

