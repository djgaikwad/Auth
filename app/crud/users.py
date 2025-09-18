import csv, os, io
from typing import Optional, List, Dict
from app.core.config import settings
from app.schemas.user import UserCreate, UserUpdate, UserOut, DashboardStats
from app.core.security import hash_password

FIELDS = [
    "username","password","email","department_name","department_code",
    "dept_admin_email","status","user_type"
]

def _ensure_file():
    os.makedirs(os.path.dirname(settings.DATA_FILE), exist_ok=True)
    if not os.path.exists(settings.DATA_FILE):
        with open(settings.DATA_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
        # seed one admin
        create_user(UserCreate(
            username="sysadmin",
            password="admin123",
            email="admin@example.com",
            department_name="IT",
            department_code="IT",
            dept_admin_email="admin@example.com",
            status="active",
            user_type="admin"
        ))

def _load_all() -> List[Dict[str,str]]:
    _ensure_file()
    with open(settings.DATA_FILE, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)

def _save_all(rows: List[Dict[str,str]]):
    with open(settings.DATA_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)

def get_user(username: str) -> Optional[UserOut]:
    rows = _load_all()
    for r in rows:
        if r["username"] == username:
            return UserOut(**r)
    return None

def list_users(q: Optional[str]=None) -> List[UserOut]:
    rows = _load_all()
    out = []
    for r in rows:
        if not q or any(q.lower() in (r[field] or "").lower() for field in ["username","email","department_name","department_code"]):
            out.append(UserOut(**r))
    return out

def create_user(user_in: UserCreate) -> UserOut:
    rows = _load_all()
    if any(r["username"] == user_in.username for r in rows):
        raise ValueError("Username already exists")
    if any(r["email"] == user_in.email for r in rows):
        raise ValueError("Email already exists")
    rec = {
        "username": user_in.username,
        "password": hash_password(user_in.password),
        "email": user_in.email,
        "department_name": user_in.department_name,
        "department_code": user_in.department_code,
        "dept_admin_email": user_in.dept_admin_email,
        "status": user_in.status or "active",
        "user_type": user_in.user_type or "client",
    }
    rows.append(rec)
    _save_all(rows)
    return UserOut(**rec)

def update_user(username: str, update: UserUpdate) -> UserOut:
    rows = _load_all()
    found = False
    for r in rows:
        if r["username"] == username:
            if update.password is not None:
                r["password"] = hash_password(update.password)
            if update.email is not None:
                r["email"] = update.email
            if update.department_name is not None:
                r["department_name"] = update.department_name
            if update.department_code is not None:
                r["department_code"] = update.department_code
            if update.dept_admin_email is not None:
                r["dept_admin_email"] = update.dept_admin_email
            if update.status is not None:
                r["status"] = update.status
            if update.user_type is not None:
                r["user_type"] = update.user_type
            found = True
            break
    if not found:
        raise ValueError("User not found")
    _save_all(rows)
    return UserOut(**r)

def delete_user(username: str):
    rows = _load_all()
    new_rows = [r for r in rows if r["username"] != username]
    if len(new_rows) == len(rows):
        raise ValueError("User not found")
    _save_all(new_rows)

def get_dashboard_stats() -> DashboardStats:
    rows = _load_all()
    total = len(rows)
    active = sum(1 for r in rows if r["status"] == "active")
    inactive = total - active
    by_dept = {}
    for r in rows:
        code = r["department_code"] or "NA"
        by_dept[code] = by_dept.get(code, 0) + 1
    return DashboardStats(total_users=total, active_users=active, inactive_users=inactive, users_by_department=by_dept)
