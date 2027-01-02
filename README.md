# Staff Leave Management System

A simple web app built by a five-member team for managing staff leave requests, yearly leave balances, and single manager approvals.

## 1. Tech Stack & Project Decisions

| Area | Decision |
| --- | --- |
| **Backend** | Django & Django REST Framework |
| **Frontend** | React (Vite + React Router DOM) |
| **Database** | SQLite |
| **Approval workflow** | Single manager approval |
| **Leave calculation** | Working days only (Monday–Friday) |
| **Leave entitlement** | Yearly per employee and leave type |
| **User roles** | Employee, Manager, Admin |

See [DATABASE_DESIGN.md](DATABASE_DESIGN.md) for the shared database plan.

## 2. Project Structure

```text
LeaveManagement/
├── backend/
│   ├── config/            # Django project settings & URLs
│   ├── employees/         # Member 1: staff profiles & roles
│   ├── leave_types/       # Member 2: leave types & yearly balances
│   ├── leave_requests/    # Member 3: leave applications
│   ├── leave_approvals/   # Member 4: approve / reject workflow
│   ├── dashboard/         # Member 5: summaries & reports
│   ├── manage.py
│   └── requirements.txt
├── frontend/              # React + Vite frontend
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   ├── layouts/
│   │   ├── pages/
│   │   │   ├── auth/
│   │   │   │   └── Login.jsx
│   │   │   ├── dashboard/
│   │   │   │   ├── EmployeeDashboard.jsx
│   │   │   │   ├── ManagerDashboard.jsx
│   │   │   │   └── AdminDashboard.jsx
│   │   │   └── leave/
│   │   │       ├── ApplyLeave.jsx
│   │   │       └── LeaveHistory.jsx
│   │   ├── services/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── .gitignore
├── DATABASE_DESIGN.md
└── README.md
```

> `.venv/`, `db.sqlite3`, and `frontend/node_modules/` are local files ignored by Git.

## 3. Prerequisites

- Python 3.10+ (add to PATH on Windows)
- Node.js & npm (for the React frontend later)
- Git
- VS Code (or your preferred editor)

## 4. Backend Setup (Windows PowerShell)

```powershell
# 1. Go to the backend folder
cd backend

# 2. Create the virtual environment (first time only)
python -m venv .venv

# 3. Activate the virtual environment
.\.venv\Scripts\Activate.ps1

# 4. Install dependencies (first time or after pulling updates)
pip install -r requirements.txt

# 5. Copy the env template and set your local admin credentials (first time only)
Copy-Item .env.example .env
# Edit backend/.env with your local ADMIN_USERNAME, ADMIN_EMAIL, and ADMIN_PASSWORD

# 6. Apply database migrations (first time or after model changes)
python manage.py migrate

# 7. Seed your local Admin account from backend/.env
python manage.py seed_admin

# 8. (Optional, local dev only) Seed demo Employee & Manager accounts and sample data
python manage.py seed_demo

# 9. Start the Django server (http://127.0.0.1:8000/)
python manage.py runserver
```

- Admin panel: `http://127.0.0.1:8000/admin/`
- To reset your local admin password from `backend/.env`: `python manage.py seed_admin --update-password`
- `seed_demo` is safe to re-run (idempotent) and only runs when `DEBUG=True`. Pass `--update-password` to reset demo passwords.
- Local demo logins created by `seed_demo`:
  - **Employee:** `apt_employee_demo` / `DemoOnly123!`
  - **Manager:** `apt_manager_demo` / `DemoOnly123!`
- Press `Ctrl + C` to stop the server.
- Run `deactivate` when done.
- If PowerShell blocks activation: `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser`

## 4.1 Frontend Setup (React + Vite)

React + Vite frontend initialization is completed inside `frontend/` with JavaScript/JSX and React Router DOM. All pages are currently minimal placeholders (no styling, forms, authentication, or backend API integration yet).

### Placeholder Pages & Configured Routes

| Route | Page File | Component |
| --- | --- | --- |
| `/login` | `frontend/src/pages/auth/Login.jsx` | `Login` |
| `/employee/dashboard` | `frontend/src/pages/dashboard/EmployeeDashboard.jsx` | `EmployeeDashboard` |
| `/manager/dashboard` | `frontend/src/pages/dashboard/ManagerDashboard.jsx` | `ManagerDashboard` |
| `/admin/dashboard` | `frontend/src/pages/dashboard/AdminDashboard.jsx` | `AdminDashboard` |
| `/leave/apply` | `frontend/src/pages/leave/ApplyLeave.jsx` | `ApplyLeave` |
| `/leave/history` | `frontend/src/pages/leave/LeaveHistory.jsx` | `LeaveHistory` |

### Install Dependencies & Start Dev Server

```powershell
# 1. Go to the frontend folder
cd frontend

# 2. Install dependencies (first time or after pulling updates)
npm install

# 3. Start the Vite development server (http://localhost:5173/)
npm run dev
```

- Press `Ctrl + C` to stop the server.
- Backend CORS is already configured for `http://localhost:5173`.

## 5. Git Workflow

```powershell
# 1. Pull the latest main branch
git checkout main
git pull origin main

# 2. Create your own branch
git checkout -b feature/<task-name>

# 3. Stage and commit your work
git add .
git commit -m "Short description of changes"

# 4. Push your branch and open a Pull Request
git push -u origin feature/<task-name>
```

## 6. Current Progress

### Completed
- [x] Created the shared GitHub repository.
- [x] Created and configured the Django backend project (`config/`).
- [x] Created and activated the Python virtual environment (`.venv`).
- [x] Installed Django, Django REST Framework, and `django-cors-headers`.
- [x] Configured Django settings, CORS (`http://localhost:5173`), and SQLite.
- [x] Created and registered five Django apps: `employees`, `leave_types`, `leave_requests`, `leave_approvals`, and `dashboard`.
- [x] Documented the shared database plan in `DATABASE_DESIGN.md`.
- [x] Initialized the React + Vite frontend (`frontend/`) with React Router DOM and six placeholder pages.

### Pending
- [ ] Build models and initial migrations (in dependency order).
- [ ] Build serializers, views, permissions, and API endpoints.
- [ ] Test APIs and add authentication.
- [ ] Build out frontend UI and connect the React frontend to the Django API.
- [ ] Final integration testing and review.

## 7. Development Stages

| Stage | Task | Owner |
| --- | --- | --- |
| 1 | `employees` app (`Employee` model & API) | Member 1 |
| 2 | `leave_types` app (`LeaveType`, `LeaveBalance` & API) | Member 2 |
| 3 | `leave_requests` app (`LeaveRequest` & working-day logic) | Member 3 |
| 4 | `leave_approvals` app (`LeaveApproval` & manager rules) | Member 4 |
| 5 | `dashboard` app (read-only summary APIs) | Member 5 |
| 6 | React frontend & API integration | All members |

## 8. Team Instructions & Notes

- **Always activate `.venv`** before running any Django or pip command.
- **Re-install requirements** after pulling updates. If you add a package, run `pip freeze > requirements.txt` and commit it.
- **Only edit your own app.** Coordinate with the owner before changing another app's models, migrations, `settings.py`, or `urls.py`.
- **Generate migrations only for your app:** `python manage.py makemigrations <your_app>`.
- **Follow the migration order:** `employees` → `leave_types` → `leave_requests` → `leave_approvals` → `dashboard` (no models initially).
- **Never commit** `.venv/`, `venv/`, `db.sqlite3`, `.env`, or secrets.
- **Keep this `README.md` updated** as tasks are completed or setup steps change.
