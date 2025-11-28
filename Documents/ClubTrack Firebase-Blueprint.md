# **App Name**: ClubTrack

  

## Core Features:

  

- User Authentication: Secure user registration, login, and JWT-based session management. Profile management with editable name, phone, and optional avatar. Role-based UI (Admin vs Member). Initial admin auto-setup: Email: admin@gmail.com, Password: admin@123 (hashed in DB). Token auto-refresh, and logout confirmation animations. UI Elements: Login page with two inputs (Email, Password) and CTA button in Accent Blue (#3F51B5). Profile screen with avatar upload, editable fields, and inline success messages. Smooth fade transitions between auth screens.

- Expense Management: Add expenses and split among members equally, by percentage, or custom. “Who owes whom” summary after each addition. Real-time calculation of shares with inline editing. Categorized expenses: Food, Alcohol, Rent, Electricity, Water, Miscellaneous. Expense detail cards showing payer, participants, date, and amount. Quick-add modal for small shared items (like Carrom Powder). UI Elements: Floating Action Button (FAB) → Add Expense (material-icon: add). Category icons: 🍕 Food, 🍺 Drinks, 💡 Electricity, 💧 Water. Animated expense expansion (ease-out transition). Alternating background highlights for rows (#F5F5F5 on hover).

- Recurring Expenses: Automate recurring expenses: Rent, Electricity, Water Refill. Cyclic assignment for water refills among members. Editable recurring rules and next-due tracking. Visual timeline of upcoming dues (scrollable). UI Elements: Dashboard widget: “Next Due” with animated countdown pulse. Progress rings for monthly recurring bills. Color codes: 🏠 Rent – Deep Purple (#673AB7), 💧 Water – Blue (#3F51B5), ⚡ Electricity – Amber (#FFC107).

- Debt/Credit Analyzer: Automatic balance calculation for each member. Displays “You owe X ₹ to Y” and vice versa. Simplified transaction graph for minimal settlements. One-tap “Settle Up” → records transaction & animates success. UI Elements: Dual-column view: Debts (Red #F44336) / Credits (Green #4CAF50). Animated checkmark → morphs into “Settled!” text (Framer Motion). Pie/bar charts for expense distribution.

- Shared Item Tracking: Manage spontaneous purchases (snacks, powder, utilities). Quick-add option with predefined members or categories. Repeat toggle for weekly/biweekly items. UI Elements: “Quick Add” popup (material-icon: receipt_long). Micro-interactions: Add button pulse, Subtle confetti burst on success.

- Dashboard & Reports: User Dashboard: Shows total monthly spend, dues, credits, You Owe, You Are Owed, and history cards. Category-wise spending breakdown. Export monthly reports (PDF/Excel). Admin Dashboard: Overview of all members, total rent/expenses, upcoming recurring bills. Filter and export summaries. UI Elements: Dashboard greeting: “Hi, [Name] 👋”. KPI cards with glassmorphic blur and purple border-left highlight (#673AB7). Animated charts via Chart.js / Framer Motion. Ripple effect on “Export” buttons.

- Automated Notifications: Smart reminders for due rent and bills: 1 day before due, On due date. Toasts, in-app alerts, and optional browser push. UI Elements: Notification bell icon (notifications_active) → bounce + glow on new alert. Slide-up notification drawer. Alert colors: Warning: Amber, Info: Blue, Success: Green.

  

## Style Guidelines:

  

- Primary color: Deep Purple #673AB7 (buttons, headers, actives).

- Background color: Light Gray #EEEEEE.

- Accent color: Indigo Blue #3F51B5 (links, highlights).

- Success: Emerald Green #4CAF50.

- Error: Coral Red #F44336.

- Font: 'Inter', sans-serif (400 body / 600 headings).

- Icons: Material Symbols Outlined (rounded).

- Corner Radius: 12–16px (cards/buttons).

- Shadow: 0 4px 12px rgba(0,0,0,0.08).

- Transitions: 0.2–0.4s ease-in-out.

- Glassmorphism: blur(20px), background rgba(255,255,255,0.7).

- Accessibility: All icons have aria-labels, 4.5:1 contrast.

- Mobile-first responsive layout using CSS grid for clear alignment. Breakpoints will ensure readability and ease of navigation on all devices. Tablet (≥768px): two-column layout. Desktop (≥1024px): responsive grid with 20px gap. Sticky bottom nav bar with 5 icons: 1. Dashboard (home), 2. Expenses (payments), 3. Add (add_circle), 4. Balance (account_balance_wallet), 5. Profile (person). Interactions: Slide-left/right transition between tabs. Glow animation on active FAB. Lazy-loaded tab components for speed.

- Subtle transitions when loading new data, expanding expense details, and confirming transactions, to give the interface a fluid feel. Animations & Interactions: Page Load → Fade-in + Scale (300ms), Button Press → Ripple effect (150ms), Add Expense → Slide-in Card (250ms), Settlement Success → Confetti + Check morph (400ms), Tab Switch → Slide transition (X-axis) (250ms), Notification → Bell bounce + glow (300ms), Modal → Fade + upward slide (200ms).

- Smart defaults (auto-select all members for equal splits). Inline form validation (red underline, tooltip). Persistent split-type memory. Toasts for actions (expense added, profile updated). Scroll-to-top after long list views. Loading states with animated skeletons. Empty states with soft gray illustrations and encouraging text.