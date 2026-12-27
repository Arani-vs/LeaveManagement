# Staff Leave Management System

A web application built with **Django REST Framework** (backend), **SQLite** (database), and **React** (frontend — coming soon).

## Prerequisites

- Python 3.10+ (add to PATH on Windows)
- Node.js & npm (for future frontend)
- Git
- VS Code (or preferred IDE)

## Project Structure

```text
LeaveManagement/
├── backend/
│   ├── config/
│   │   ├── __init__.py
│   │   ├── asgi.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── manage.py
│   └── requirements.txt
├── .gitignore
└── README.md
```

> `frontend/` has not been added yet. `.venv/` and `db.sqlite3` are local files ignored by Git.

## Backend Setup & Run (Windows PowerShell)

```powershell
# 1. Go to the backend folder
cd backend

# 2. Create a virtual environment (first time only)
python -m venv .venv

# 3. Activate the virtual environment
.\.venv\Scripts\Activate.ps1

# 4. Install dependencies (first time or after pulling updates)
pip install -r requirements.txt

# 5. Apply database migrations (first time or after model changes)
python manage.py migrate

# 6. Start the development server (http://127.0.0.1:8000/)
python manage.py runserver
```

- Press `Ctrl + C` to stop the server.
- Run `deactivate` when finished.
- If PowerShell blocks activation: `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser`

*(Admin panel is available at `http://127.0.0.1:8000/admin/`.)*

## Frontend Setup (React)

Not configured yet. Setup steps will be added here once `frontend/` is created.  
*(Backend CORS is already configured for `http://localhost:5173`.)*

## Daily Collaborator Rules

- **Activate `.venv`** every time before running backend commands.
- **Install from `requirements.txt`** after pulling changes. If you add a package, run `pip freeze > requirements.txt` and commit it.
- **Never commit** `.venv/`, `venv/`, `db.sqlite3`, `.env`, or secrets.
- **Pull latest `main`** before starting work:
  ```powershell
  git checkout main
  git pull origin main
  ```
- **Work on your own branch** for each task:
  ```powershell
  git checkout -b feature/<task-name>
  ```
- **Commit and push** your changes, then open a Pull Request:
  ```powershell
  git add .
  git commit -m "Short description of changes"
  git push -u origin feature/<task-name>
  ```
- **Update this `README.md`** whenever setup steps or dependencies change.
