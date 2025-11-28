# """
# URL configuration for core project.

# The `urlpatterns` list routes URLs to views. For more information please see:
#     https://docs.djangoproject.com/en/4.2/topics/http/urls/
# Examples:
# Function views
#     1. Add an import:  from my_app import views
#     2. Add a URL to urlpatterns:  path('', views.home, name='home')
# Class-based views
#     1. Add an import:  from other_app.views import Home
#     2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
# Including another URLconf
#     1. Import the include() function: from django.urls import include, path
#     2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
# """
# from django.contrib import admin
# from django.urls import path, include
# from django.conf import settings
# from django.conf.urls.static import static
# from django.views.generic import RedirectView
# from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
# from accounts.serializers import CustomTokenObtainPairSerializer
# from drf_yasg.views import get_schema_view
# from drf_yasg import openapi

# schema_view = get_schema_view(
#     openapi.Info(
#         title="ClubTrack API",
#         default_version='v1',
#         description="ClubTrack Expense Management API",
#     ),
#     public=True,
# )

# from .views import (
#     login_view, dashboard_view, expenses_list_view, expenses_add_view,
#     balance_summary_view, balance_settle_view, profile_view, health_check,
#     notifications_list_view, admin_users_view, admin_expense_approvals_view,
#     admin_settlements_view, admin_categories_view, admin_config_view,
#     settlements_list_view, expenses_edit_view
# )

# urlpatterns = [
#     path('admin/', admin.site.urls),
#     path('', RedirectView.as_view(url='/dashboard/', permanent=False)),
#     path('auth/login/', login_view, name='login'),
#     path('dashboard/', dashboard_view, name='dashboard'),
#     path('expenses/', expenses_list_view, name='expenses-list'),
#     path('expenses/add/', expenses_add_view, name='expenses-add'),
#     path('balance/', balance_summary_view, name='balance-summary'),
#     path('balance/settle/', balance_settle_view, name='balance-settle'),
#     path('profile/', profile_view, name='profile'),
#     path('notifications/', notifications_list_view, name='notifications-list'),
#     path('settlements/', settlements_list_view, name='settlements-list'),
#     path('expenses/edit/<int:expense_id>/', expenses_edit_view, name='expenses-edit'),
#     path('admin/users/', admin_users_view, name='admin-users'),
#     path('admin/expenses/approvals/', admin_expense_approvals_view, name='admin-expense-approvals'),
#     path('admin/settlements/', admin_settlements_view, name='admin-settlements'),
#     path('admin/categories/', admin_categories_view, name='admin-categories'),
#     path('admin/config/', admin_config_view, name='admin-config'),
#     path('api/v1/auth/login/', TokenObtainPairView.as_view(serializer_class=CustomTokenObtainPairSerializer), name='token_obtain_pair'),
#     path('api/v1/auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
#     path('api/v1/', include('accounts.urls')),
#     path('api/v1/expenses/', include('expenses.urls')),
#     path('api/v1/recurring/', include('recurring.urls')),
#     path('api/v1/dashboard/', include('dashboard.urls')),
#     path('api/v1/', include('notifications.urls')),
#     path('api/v1/admin/', include('admin_app.urls')),
#     path('api/v1/health/', health_check, name='health-check'),
#     path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
#     path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
# ]

# if settings.DEBUG:
#     urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
#     urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)



"""
URL configuration for core project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView
from django.contrib.staticfiles.urls import staticfiles_urlpatterns

# ----------------------------------------------------------------------
# Swagger / ReDoc
# ----------------------------------------------------------------------
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from accounts.serializers import CustomTokenObtainPairSerializer
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework import permissions

# ---- Build the base URL for the OpenAPI schema -----------------------
schema_url = "http://localhost:8000"
if not settings.DEBUG and settings.ALLOWED_HOSTS:
    schema_url = f"https://{settings.ALLOWED_HOSTS[0]}"

# ---- Allow public access in DEBUG ------------------------------------
permission_classes = (permissions.AllowAny,) if settings.DEBUG else (permissions.IsAuthenticated,)

schema_view = get_schema_view(
    openapi.Info(
        title="ClubTrack API",
        default_version="v1",
        description="ClubTrack Expense Management API",
        url=schema_url,
    ),
    public=True,
    permission_classes=permission_classes,
)

# ----------------------------------------------------------------------
# Views (your existing ones)
# ----------------------------------------------------------------------
from .views import (
    login_view,
    dashboard_view,
    expenses_list_view,
    expenses_add_view,
    balance_summary_view,
    balance_settle_view,
    admin_users_view,
    admin_user_add_view,
    admin_user_edit_view,
    admin_expense_approvals_view,
    admin_settlements_view,
    admin_categories_view,
    admin_config_view,
    settlements_list_view,
    notifications_list_view,
    bulk_settle_view,
    recurring_expenses_view,
    expenses_edit_view,
    profile_view,
    health_check,
    reports_view,
    admin_statistics_view,
    admin_electricity_bill_view
)

# ----------------------------------------------------------------------
# URL patterns
# ----------------------------------------------------------------------
urlpatterns = [
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(url='/dashboard/', permanent=False)),

    # ---- Web UI routes ------------------------------------------------
    path('auth/login/', login_view, name='login'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('expenses/', expenses_list_view, name='expenses-list'),
    path('expenses/add/', expenses_add_view, name='expenses-add'),
    path('balance/', balance_summary_view, name='balance'),
    path('balance/settle/', balance_settle_view, name='settle'),
    path('balance/bulk/', bulk_settle_view, name='bulk-settle'),
    path('expenses/recurring/', recurring_expenses_view, name='recurring-expenses'),
    path('reports/', reports_view, name='reports'),
    path('profile/', profile_view, name='profile'),
    path('notifications/', notifications_list_view, name='notifications-list'),
    path('settlements/', settlements_list_view, name='settlements-list'),
    path('expenses/edit/<int:expense_id>/', expenses_edit_view, name='expenses-edit'),

    # ---- Admin web UI -------------------------------------------------
    path('auth/admin/users/', admin_users_view, name='admin-users'),
    path('auth/admin/users/add/', admin_user_add_view, name='admin-user-add'),
    path('auth/admin/users/edit/<int:user_id>/', admin_user_edit_view, name='admin-user-edit'),
    path('auth/admin/expenses/approvals/', admin_expense_approvals_view, name='admin-expense-approvals'),
    path('auth/admin/settlements/', admin_settlements_view, name='admin-settlements'),
    path('auth/admin/categories/', admin_categories_view, name='admin-categories'),
    path('auth/admin/config/', admin_config_view, name='admin-config'),
    path('auth/admin/statistics/', admin_statistics_view, name='admin-statistics'),
    path('auth/admin/recurring/electricity/', admin_electricity_bill_view, name='admin-electricity-bill'),

    # ---- API auth -----------------------------------------------------
    path('api/v1/auth/login/', TokenObtainPairView.as_view(serializer_class=CustomTokenObtainPairSerializer),
         name='token_obtain_pair'),
    path('api/v1/auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # ---- API includes -------------------------------------------------
    path('api/v1/', include('accounts.urls')),
    path('api/v1/expenses/', include('expenses.urls')),
    path('api/v1/recurring/', include('recurring.urls')),
    path('api/v1/dashboard/', include('dashboard.urls')),
    path('api/v1/', include('notifications.urls')),
    path('api/v1/admin/', include('admin_app.urls')),

    # ---- Health & docs ------------------------------------------------
    path('api/v1/health/', health_check, name='health-check'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
]

# ----------------------------------------------------------------------
# Serve static / media / drf-yasg assets in DEBUG
# ----------------------------------------------------------------------
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += staticfiles_urlpatterns()   # <-- serves drf_yasg static files