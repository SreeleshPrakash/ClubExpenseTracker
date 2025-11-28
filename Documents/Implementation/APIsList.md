# ClubExpenseSplit API Documentation

## Overview
This document provides a comprehensive list of all API endpoints used in the ClubExpenseSplit application, separated into general and admin-specific categories.

---

## General API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/login/` | User login with email and password |
| POST | `/api/v1/auth/refresh/` | Refresh JWT access token |

### User Management
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/members/me/` | Get current user profile |
| GET | `/api/v1/members/` | Get all members list |
| POST | `/api/v1/members/` | Register new member |
| PATCH | `/api/v1/members/{id}/update_profile/` | Update user profile information |

### Expenses
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/expenses/expenses/` | List expenses with optional filtering |
| POST | `/api/v1/expenses/expenses/` | Create new expense |
| GET | `/api/v1/expenses/expenses/{id}/` | Get expense details by ID |
| POST | `/api/v1/expenses/expenses/{id}/request_edit/` | Request expense edit (requires admin approval) |
| GET | `/api/v1/expenses/{id}/` | Alternative endpoint to get expense |

### Categories
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/expenses/categories/` | Get all expense categories |
| POST | `/api/v1/expenses/categories/` | Create new expense category |
| PATCH | `/api/v1/expenses/categories/{id}/` | Update expense category |
| DELETE | `/api/v1/expenses/categories/{id}/` | Delete expense category |

### Settlements
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/expenses/settlements/` | List all settlements |
| POST | `/api/v1/expenses/settlements/` | Create new settlement |
| POST | `/api/v1/expenses/settlements/{id}/confirm/` | Confirm settlement |
| POST | `/api/v1/expenses/settlements/{id}/reject/` | Reject settlement with reason |
| DELETE | `/api/v1/expenses/settlements/{id}/` | Cancel settlement |
| GET | `/api/v1/expenses/balance/summary/` | Get balance summary for all members |

### Notifications
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/notifications/` | List user notifications |
| GET | `/api/v1/notifications/unread_count/` | Get unread notification count |
| PATCH | `/api/v1/notifications/{id}/mark_read/` | Mark notification as read |
| POST | `/api/v1/notifications/mark_all_read/` | Mark all notifications as read |
| DELETE | `/api/v1/notifications/{id}/` | Delete specific notification |
| DELETE | `/api/v1/notifications/clear_all/` | Clear all notifications |

### Water Duty
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/water-duty/settings/` | Get water duty rotation settings |
| POST | `/api/v1/water-duty/settings/` | Update water duty settings |
| GET | `/api/v1/water-duty/duties/` | Get water duties for specific month/year |
| POST | `/api/v1/water-duty/duties/{id}/complete/` | Mark water duty as complete |

### Recurring Expenses
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/recurring-expenses/rules/` | List recurring expense rules |
| POST | `/api/v1/recurring-expenses/rules/` | Create new recurring expense rule |
| PATCH | `/api/v1/recurring-expenses/rules/{id}/` | Update recurring expense rule |
| DELETE | `/api/v1/recurring-expenses/rules/{id}/` | Delete recurring expense rule |
| GET | `/api/v1/recurring/upcoming/` | Get upcoming recurring expenses |

### Dashboard & Reports
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/dashboard/summary/` | Get dashboard summary data |
| GET | `/api/v1/reports/data/` | Get reports data with filters |

---

## Admin-Specific API Endpoints

### Admin Users Management
| Method | Endpoint | Description | Admin Only |
|--------|----------|-------------|------------|
| GET | `/api/v1/auth/admin/users/` | List all users in the system | ✅ |
| GET | `/api/v1/auth/admin/users/{id}/` | Get detailed user information | ✅ |
| POST | `/api/v1/auth/admin/users/` | Create new user account | ✅ |
| PATCH | `/api/v1/auth/admin/users/{id}/` | Update user account details | ✅ |
| DELETE | `/api/v1/auth/admin/users/{id}/` | Delete user account | ✅ |

### Admin Expense Approvals
| Method | Endpoint | Description | Admin Only |
|--------|----------|-------------|------------|
| GET | `/api/v1/auth/admin/expenses/approvals/` | Get pending expense edit approvals | ✅ |
| POST | `/api/v1/auth/admin/expenses/{id}/approve/` | Approve expense edit request | ✅ |
| POST | `/api/v1/auth/admin/expenses/{id}/reject/` | Reject expense edit request | ✅ |

### Admin Configuration
| Method | Endpoint | Description | Admin Only |
|--------|----------|-------------|------------|
| GET | `/api/v1/auth/admin/config/` | Get system configuration settings | ✅ |
| PATCH | `/api/v1/auth/admin/config/` | Update system configuration | ✅ |

### Admin Statistics
| Method | Endpoint | Description | Admin Only |
|--------|----------|-------------|------------|
| GET | `/api/v1/auth/admin/statistics/` | Get comprehensive system statistics | ✅ |

---

## API Base URL
All API endpoints use the base URL: `http://localhost:8000/api/v1`

## Authentication
- **Type**: JWT Bearer Token
- **Header**: `Authorization: Bearer <access_token>`
- **Token Storage**: Stored in localStorage as `access_token`
- **Refresh Token**: Stored in localStorage as `refresh_token`

## Response Format
All APIs return JSON responses with the following common structure:
```json
{
  "results": [],  // For list endpoints
  "count": 0,     // Total count for paginated results
  "next": null,   // Next page URL
  "previous": null // Previous page URL
}
```

## Error Handling
Standard HTTP status codes are used:
- `200` - Success
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `500` - Server Error

Error responses include:
```json
{
  "detail": "Error description",
  "field_name": ["Field-specific error"]
}
```

## API Usage Notes

1. **Admin Endpoints**: Require user with `is_admin: true` in their profile
2. **Pagination**: List endpoints support `page` and `page_size` parameters
3. **Filtering**: Many endpoints support query parameters for filtering
4. **Rate Limiting**: Not currently implemented
5. **CORS**: Configured for frontend-backend communication

## Total API Count
- **General APIs**: 31 endpoints
- **Admin APIs**: 9 endpoints
- **Total**: 40 endpoints

---

*Last Updated: November 2025*
