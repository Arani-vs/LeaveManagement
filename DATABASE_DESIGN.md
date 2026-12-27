# Database Design

Shared database plan for the **Staff Leave Management System** (Django, Django REST Framework, SQLite).

## 1. Overview

- **Database:** SQLite (`backend/db.sqlite3`)
- **Approval:** Single manager approval
- **Leave days:** Working days only (Monday–Friday; weekends excluded)
- **Entitlement:** Yearly allocation per employee and leave type
- **Roles:** `EMPLOYEE`, `MANAGER`, `ADMIN`

## 2. One Shared Database

All five Django apps share **one SQLite database** (`backend/db.sqlite3`).

- Each app manages its own tables inside the same database.
- Apps link to each other with foreign keys (e.g., `'employees.Employee'`).
- `db.sqlite3` is ignored by Git — each member builds it locally with `python manage.py migrate`.

## 3. `Employee` (`employees` app)

| Field | Type | Notes |
| --- | --- | --- |
| `id` | `BigAutoField` | Primary key |
| `user` | `OneToOneField('auth.User')` | Login account, `CASCADE` |
| `employee_code` | `CharField(20)` | Unique (e.g., `EMP001`) |
| `full_name` | `CharField(150)` | Required |
| `email` | `EmailField` | Unique |
| `department` | `CharField(100)` | Required |
| `job_title` | `CharField(100)` | Optional |
| `role` | `CharField(20)` | `EMPLOYEE`, `MANAGER`, `ADMIN` |
| `manager` | `ForeignKey('self')` | Nullable, `SET_NULL` |
| `date_joined` | `DateField` | Required |
| `is_active` | `BooleanField` | Default `True` |
| `created_at` / `updated_at` | `DateTimeField` | Auto timestamps |

**Relationships:** 1-to-1 with `auth.User`; self-link for `manager`; 1-to-many with `LeaveBalance`, `LeaveRequest`, and `LeaveApproval` (as `approver`).

## 4. `LeaveType` (`leave_types` app)

| Field | Type | Notes |
| --- | --- | --- |
| `id` | `BigAutoField` | Primary key |
| `name` | `CharField(50)` | Unique (e.g., Annual, Sick, Casual) |
| `description` | `TextField` | Optional |
| `default_days_per_year` | `PositiveIntegerField` | Default yearly working days |
| `is_paid` | `BooleanField` | Default `True` |
| `requires_reason` | `BooleanField` | Default `True` |
| `is_active` | `BooleanField` | Default `True` |
| `created_at` / `updated_at` | `DateTimeField` | Auto timestamps |

**Relationships:** 1-to-many with `LeaveBalance` and `LeaveRequest`.

## 5. `LeaveBalance` (`leave_types` app)

| Field | Type | Notes |
| --- | --- | --- |
| `id` | `BigAutoField` | Primary key |
| `employee` | `ForeignKey('employees.Employee')` | `CASCADE` |
| `leave_type` | `ForeignKey('leave_types.LeaveType')` | `PROTECT` |
| `year` | `PositiveIntegerField` | Calendar year (e.g., `2026`) |
| `allocated_days` | `PositiveIntegerField` | Yearly quota |
| `used_days` | `PositiveIntegerField` | Default `0` |
| `created_at` / `updated_at` | `DateTimeField` | Auto timestamps |

- **Unique constraint:** `(employee, leave_type, year)` must be unique.
- **Remaining days:** Calculated as `allocated_days - used_days` (not stored).

**Relationships:** Many-to-1 with `Employee` and `LeaveType`.

## 6. `LeaveRequest` (`leave_requests` app)

| Field | Type | Notes |
| --- | --- | --- |
| `id` | `BigAutoField` | Primary key |
| `employee` | `ForeignKey('employees.Employee')` | `CASCADE` |
| `leave_type` | `ForeignKey('leave_types.LeaveType')` | `PROTECT` |
| `start_date` | `DateField` | Required |
| `end_date` | `DateField` | Must be `>= start_date` |
| `total_days` | `PositiveIntegerField` | Working days only (Mon–Fri) |
| `reason` | `TextField` | Required if leave type needs it |
| `status` | `CharField(20)` | `PENDING`, `APPROVED`, `REJECTED`, `CANCELLED` |
| `created_at` / `updated_at` | `DateTimeField` | Auto timestamps |

**Relationships:** Many-to-1 with `Employee` and `LeaveType`; 1-to-1 with `LeaveApproval`.

## 7. `LeaveApproval` (`leave_approvals` app)

| Field | Type | Notes |
| --- | --- | --- |
| `id` | `BigAutoField` | Primary key |
| `leave_request` | `OneToOneField('leave_requests.LeaveRequest')` | Unique, `CASCADE` |
| `approver` | `ForeignKey('employees.Employee')` | Manager or Admin, `PROTECT` |
| `decision` | `CharField(20)` | `APPROVED` or `REJECTED` |
| `comment` | `TextField` | Required when `REJECTED` |
| `decided_at` | `DateTimeField` | Auto timestamp |

**Relationships:** 1-to-1 with `LeaveRequest`; many-to-1 with `Employee` (as `approver`).

When saved, update `LeaveRequest.status` (and add `total_days` to `LeaveBalance.used_days` if approved) inside `transaction.atomic()`.

## 8. `dashboard` App

`dashboard` has **no model initially**. It only reads and summarizes data from the other four apps (counts, pending requests, balances, team overview), so we avoid duplicate data and extra migrations.

## 9. ER Diagram

```mermaid
erDiagram
    AUTH_USER ||--|| EMPLOYEE : "links to"
    EMPLOYEE ||--o{ EMPLOYEE : "manages"
    EMPLOYEE ||--o{ LEAVE_BALANCE : "has"
    LEAVE_TYPE ||--o{ LEAVE_BALANCE : "defines"
    EMPLOYEE ||--o{ LEAVE_REQUEST : "submits"
    LEAVE_TYPE ||--o{ LEAVE_REQUEST : "type of"
    LEAVE_REQUEST ||--o| LEAVE_APPROVAL : "has"
    EMPLOYEE ||--o{ LEAVE_APPROVAL : "decides"
```

> `LEAVE_BALANCE` has a unique constraint on `(employee, leave_type, year)`.

## 10. Team Allocation

| Member | App | Models |
| --- | --- | --- |
| Member 1 | `employees` | `Employee` |
| Member 2 | `leave_types` | `LeaveType`, `LeaveBalance` |
| Member 3 | `leave_requests` | `LeaveRequest` |
| Member 4 | `leave_approvals` | `LeaveApproval` |
| Member 5 | `dashboard` | None initially |

## 11. Business Rules

1. No overlapping `PENDING` or `APPROVED` requests for the same employee.
2. `end_date` cannot be earlier than `start_date`.
3. Only the assigned manager or an `ADMIN` can approve or reject.
4. A `REJECTED` decision requires a comment.
5. Only one approval decision per request (`OneToOneField`).
6. Employees cannot approve their own requests.
7. Leave balances are tracked per `year` and count Monday–Friday only.

## 12. Ownership & Migrations

- **Only edit your own app's models and migrations.** Ask the owner if you need a change in another app.
- **Do not commit `db.sqlite3`.**
- **Merge initial migrations in order:**
  1. `employees`
  2. `leave_types`
  3. `leave_requests`
  4. `leave_approvals`
  5. `dashboard` (no migrations)
- **Before migrating:** Pull latest `main`, then run `python manage.py makemigrations <your_app>` and `python manage.py migrate`.
- **Never edit merged migrations** — always create a new migration for changes.
