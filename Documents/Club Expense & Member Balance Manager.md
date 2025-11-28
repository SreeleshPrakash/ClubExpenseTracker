# PROJECT: Club Expense & Member Balance Manager
## 🧭 Project Overview

**Goal:**  
A web-based (mobile-friendly) expense management system for your private club (like a mini Splitwise) — to track rent, utilities, electricity, daily hangout expenses (alcohol, food, etc.), water refills, and small shared items (like carrom powder, Assets purchased, etc), while managing how much each member owes or is owed. Recurring auto-expenses, and member balances.

**Core Concept:**  
Each member has an account → Members log their expenses → System splits them fairly (equally, by percentage, or by selected members) → Tracks debts and credits automatically → Includes monthly recurring expenses.

---

## 🧩 1. User & Authentication

### Requirements

- User registration (only Admin can invite/register new members initially).
    
- JWT-based authentication (login, logout, refresh token).
    
- Each user has:
    
    - Username
        
    - Email
        
    - Password (hashed)
        
    - Phone number (optional)
        
    - Join date
        
    - Active/Inactive status
        
    - Role (Admin / Member)
        

### Features

- Profile management (update details, profile photo).
    
- Admin dashboard to manage all members.
    
- Automatic admin creation (email: `admin@gmail.com`, username: `Admin@club.com`, password: `admin@123`).
    

---

## 💰 2. Expense Management

### Requirements

- Any member can **add an expense**.
    
- Expense includes:
    
    - Title
        
    - Description (optional)
        
    - Amount
        
    - Date
        
    - Category (Rent, Electricity, Water, Food, Alcohol, Miscellaneous, etc.)
        
    - Paid by (User)
        
    - Split type (Equal / Percentage / Custom)
        
    - Members involved (selected members)
        
    - Receipts or images (optional upload)
        

### Features

- Splitwise-style division logic:
    
    - Equal split among selected members.
        
    - Percentage-based split (custom per member).
        
    - Custom split (manual values).
        
- Track “who owes whom” automatically.
    
- Expense list with filters by category, member, and date.
    
- Auto-calculate total spent, total owed, and balance per member.
    
- Allow comments/notes for transparency.
    

---

## 🔁 3. Recurring & Systematic Expenses

### Requirements

- Room Rent (monthly, auto-split equally among all active members).
    
- Electricity Bill (every 2 months, auto-split).
    
- Water Refill (2 bottles/month, ₹70–80 each, cyclically assigned to different members).
    
- Option to add new recurring expense types in admin panel.
    

### Features

- Cron/Task (or manual trigger) to auto-generate recurring expenses.
    
- Notification or dashboard indicator for upcoming recurring bills.
    
- History log of recurring payments and who paid last time.
    

---

## 🧾 4. Debt & Credit Analyzer

### Requirements

- Each user’s profile shows:
    
    - Total amount paid.
        
    - Total share (what they owe).
        
    - Balance (Credit = Paid - Share).
        
- Show member-to-member balances.
    
- Allow one-click “settle balance” transactions.
    
- Dashboard view for all balances.
    

### Features

- Auto recalculation on every expense addition/edit/deletion.
    
- Visual charts (optional for frontend): who spends most, who owes most.
    
- Summary for each month.
    

---

## 💧 5. Miscellaneous Shared Items

### Example: Carrom Powder, Small Club Items

- Add random small shared purchases.
    
- Should be handled like normal expenses (split among all or selected members).
    
- Category-based tracking for small club utilities.
    

---

## 📅 6. Dashboard & Reports

### Requirements

- Home dashboard for each user:
    
    - Total expenses (this month)
        
    - Pending dues
        
    - Recent shared purchases
        
    - Upcoming recurring bills
        
- Admin dashboard:
    
    - Total members
        
    - Monthly rent/electricity cycle overview
        
    - Expense distribution chart
        

### Reports

- Filter by date range, member, or category.
    
- Export options (PDF/Excel).
    
- Graphical summaries.
    

---

## ⚙️ 7. Admin Panel Features

- CRUD for members and recurring expense rules.
    
- Edit or remove any expense.
    
- Generate summary reports.
    
- Manage settings (default rent, electricity cycle, water rotation members, etc.).
    
- Add/remove members to/from rotation lists.
    

---

## 🧠 8. Automation & Background Jobs

- Cron or scheduler to:
    
    - Auto-generate rent and electricity every cycle.
        
    - Assign next water refill duty based on rotation list.
        
    - Send email/notification reminders.
        

---

## 📲 9. Frontend (Mobile Web)

### Requirements

- Mobile-first design (looks like an app on phone browsers).
    
- Responsive layout.
    
- Tabs/sections:
    
    - Dashboard
        
    - Expenses
        
    - Add Expense
        
    - Members
        
    - Reports
        
    - Settings
        
- Login/Signup/Logout screens.
    
- Progressive Web App (PWA) support (optional later).
    

---

## 🔐 10. API & Integrations

### Requirements

- RESTful APIs (Django REST Framework).
    
- JWT Authentication endpoints.
    
- Swagger / ReDoc auto-generated API docs.
    
- API endpoints for:
    
    - Auth (register/login/logout)
        
    - Members
        
    - Expenses
        
    - Recurring Expenses
        
    - Settlements
        
    - Dashboard data
        

---

## 🧑‍💻 11. Tech Stack

- **Backend:** Django REST Framework
    
- **Database:** SQLite (for simplicity)
    
- **Auth:** JWT (djangorestframework-simplejwt)
    
- **Docs:** Swagger (drf-yasg)
    
- **Frontend:** HTML + Tailwind + JS (mobile layout)
    
- **Deployment:** Docker-ready (optional later)
    

---

## 🧪 12. Seed Data (Initial Setup)

- Admin User:
    
    - Username: `Admin@club.com`
        
    - Email: `admin@gmail.com`
        
    - Password: `admin@123` (hashed)
        
- 14 sample members.
    
- Recurring expense setup (rent, electricity, water).
    
- Example expenses (alcohol, food, etc.) for testing.
    

---

## 📈 13. Future Expansion Ideas

- Add settlement via UPI or payment gateway.
    
- Add reminders/notifications via WhatsApp bot or email.
    
- AI-based “spending insight” suggestions.
    
- Add multiple rooms/clubs (multi-group support).
    
- Add inventory tracking (like fridge items, snacks, etc.).
    
- Voice input for quick expense entry.
    

---

Would you like me to now generate this as a **business requirement document (BRD)** in Markdown or PDF format with proper formatting (titles, tables, and bullet lists)?  
That way, you’ll have a **downloadable official project requirement file** for reference before we proceed to implementation.