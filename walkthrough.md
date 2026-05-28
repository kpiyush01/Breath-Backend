# Walkthrough - ESG Prototype Integration

The intern-level ESG prototype has been successfully built, integrated, and verified! Here is a summary of what was accomplished, the structural changes made, and details on how you can test it.

---

## 🚀 How to Run the ESG Prototype Locally

Both servers are currently running on your system in the background:
- **Backend (Django REST Framework)**: `http://localhost:8000`
- **Frontend (React Vite)**: `http://localhost:5173`

If you ever need to start them manually in the future, follow these commands:

### Start the Backend
1. Open a terminal in [Backend](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Backend)
2. Run:
   ```powershell
   .venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000
   ```

### Start the Frontend
1. Open a terminal in [Breathe ESG](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Breathe%20ESG)
2. Run:
   ```bash
   npm run dev
   ```

---

## 🛠️ Summary of Changes

### 1. Database Setup & Seeding
- Corrected a syntax error in [manage.py](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Backend/manage.py) by removing an orphan `manage()` call.
- Created and executed Django database migrations.
- Created a custom data migration [0002_seed_tenant.py](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Backend/api/migrations/0002_seed_tenant.py) to seed a default tenant (`GreenCorp Industries` with ID 1). This ensures that data ingested from CSVs immediately maps to a valid tenant.

### 2. Django REST Framework Adjustments
- Modified [urls.py](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Backend/api/urls.py) to support:
  - Both plural `/api/records/<int:pk>/approve` and singular `/api/record/<int:pk>/approve` endpoints.
  - Slashless endpoints like `/api/records` and `/api/audit-logs`.
- Overrode `get_queryset()` in [views.py](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Backend/api/views.py) for both `EmissionRecordViewSet` and `AuditLogViewSet` to allow proper query parameter filtering (by status, suspicion flag, and tenant ID) across all router endpoints.

### 3. Frontend React integration
- Installed NPM packages `axios` and `react-router-dom` in the [Breathe ESG](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Breathe%20ESG) directory.
- Configured a base API client in [api.js](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Breathe%20ESG/src/api.js) pointing to `http://localhost:8000/api`.
- Refactored [App.jsx](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Breathe%20ESG/src/App.jsx) to use **React Router** for page navigation (`/login`, `/dashboard`, `/upload`, `/review`, `/audit`) and route guarding (unauthenticated users are redirected to `/login`, and user state persists across refreshes using `localStorage`).
- Refactored navigation layouts:
  - [Layout.jsx](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Breathe%20ESG/src/Layout.jsx) uses React Router `<Outlet />` and supports a responsive mobile sidebar drawer toggle.
  - [Sidebar.jsx](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Breathe%20ESG/src/components/Sidebar.jsx) uses `<NavLink>` with active link highlighting and triggers a navigation redirect on logout.
  - [Navbar.jsx](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Breathe%20ESG/src/components/Navbar.jsx) toggles the mobile drawer and shows the user profile.
- Rewrote pages to replace mock data with backend API requests:
  - [LoginPage.jsx](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Breathe%20ESG/src/pages/LoginPage.jsx) handles local session updates.
  - [DashboardPage.jsx](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Breathe%20ESG/src/pages/DashboardPage.jsx) fetches dashboard metrics, scope breakdowns, and recent activity logs.
  - [UploadPage.jsx](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Breathe%20ESG/src/pages/UploadPage.jsx) handles file selection, uploads using multipart form data, lists upload status, and displays row errors.
  - [ReviewPage.jsx](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Breathe%20ESG/src/pages/ReviewPage.jsx) displays ESG records, enables local filtering (All, Pending, Approved, Suspicious), and connects "Approve" button to `/api/record/:id/approve`.
  - [AuditLogPage.jsx](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Breathe%20ESG/src/pages/AuditLogPage.jsx) fetches full history of uploads and approvals, parses metadata details, and supports search filtering and CSV exporting.

### 4. Styles & Custom Aesthetics
- Replaced [index.css](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Breathe%20ESG/src/index.css) to build a beautiful, premium dark mode.
- Added custom styling definitions for CSS classes:
  - `.card`: Dark glassmorphism card styling with subtle hover animations, glows, and shadow elevations.
  - `.input-field`: Interactive dark-themed forms with blue focus rings.
  - `.btn-primary`, `.btn-secondary`, `.btn-success`, `.btn-danger`: Premium buttons with smooth gradients and hover translations.
  - `.badge-approved`, `.badge-pending`, `.badge-suspicious`: Luminous status badges.
  - `.loading-spinner`: Smooth CSS rotation spinner for AJAX request states.

---

## 📈 Verification Steps (Manual Testing)

To easily test the prototype, we created sample CSV data files in the public folder. You can download them directly from the **Upload Data** page on the app or find them here:
- [sap_sample.csv](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Breathe%20ESG/public/samples/sap_sample.csv) (Direct Fuel Emissions)
- [utility_sample.csv](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Breathe%20ESG/public/samples/utility_sample.csv) (Electricity Utilities)
- [travel_sample.csv](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Breathe%20ESG/public/samples/travel_sample.csv) (Business Travel Transportation)

### Step-by-Step Test Guide:

1. **Login**:
   - Go to `http://localhost:5173/` in your browser.
   - Enter `demo@example.com` and click **Sign In**.
2. **Upload CSV**:
   - Navigate to the **Upload Data** page.
   - Click the download links at the top to download the sample CSV files if needed.
   - Choose [sap_sample.csv](file:///c:/Users/nites/Documents/Ritesh/Projects/Adhane/Breathe%20ESG/public/samples/sap_sample.csv) in the **SAP Upload** card and click **Upload**.
   - Repeat for utility and travel logs.
3. **Verify Dashboard Metrics**:
   - Navigate to the **Dashboard** page.
   - Notice the numbers automatically updated with total records, pending, approved, and suspicious counts.
   - The emissions scopes direct/indirect percentages and top categories will display live details.
4. **Approve Records**:
   - Go to the **Review** page.
   - You will see the uploaded records. Notice that:
     - Fuel > 10,000, Electricity > 50,000, and Travel Distance > 10,000 records are marked with a flashing yellow-red `⚠️ Suspicious` badge.
     - Mileage values (e.g. miles in travel report) are normalized (multiplied by 1.609) and saved as `km`. Gallons are normalized (multiplied by 3.785) and saved as `liters`.
   - Click **Approve** on any pending record.
   - Its status instantly changes to approved.
5. **View Audit Logs**:
   - Go to the **Audit Log** page.
   - Notice the system logged the ingestion/upload event (containing the original value and units, e.g. gallons/miles) as well as the manual approval event (recording the actor e.g. `demo@example.com`).
   - Use the Search box, filter actions, or click **Export CSV** to verify the functionality.
