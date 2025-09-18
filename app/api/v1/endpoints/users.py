from fastapi import APIRouter, HTTPException, Depends, status, Body, Query
from fastapi.security import OAuth2PasswordRequestForm
from typing import List, Optional, Literal
from app.core.security import (
    create_access_token, authenticate_user, get_current_active_user,
    get_current_admin_user,
)
from app.schemas.user import (
    UserCreate, UserUpdate, UserOut, Token, LoginInput, RequestCreate, RequestOut,
    RequestUpdate, DashboardStats
)
from app.crud import users as crud_users
from app.crud import requests as crud_requests
from datetime import timedelta
from app.core.config import settings

router = APIRouter(tags=["auth-and-users"])

# ---------- Public / Registration ----------
@router.post("/register", response_model=UserOut, status_code=201)
def register(user_in: UserCreate):
    created = crud_users.create_user(user_in)
    return created

# ---------- Token ----------
@router.post("/token", response_model=Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    token = create_access_token(
        data={"sub": user.username, "role": user.user_type}, expires_delta=access_token_expires
    )
    return {"access_token": token, "token_type": "bearer"}

# Optional JSON login alias
@router.post("/login", response_model=Token)
def login_json(payload: LoginInput):
    user = authenticate_user(payload.username, payload.password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    token = create_access_token(
        data={"sub": user.username, "role": user.user_type}, expires_delta=access_token_expires
    )
    return {"access_token": token, "token_type": "bearer"}

# ---------- Admin-only: sysadmin ----------
@router.get("/sysadmin", response_model=UserOut)
def sysadmin_ping(current_admin: UserOut = Depends(get_current_admin_user)):
    return current_admin

@router.get("/sysadmin/ud", response_model=UserOut)
def sysadmin_details(current_admin: UserOut = Depends(get_current_admin_user)):
    return current_admin

@router.get("/sysadmin/dashboard", response_model=DashboardStats)
def sysadmin_dashboard(current_admin: UserOut = Depends(get_current_admin_user)):
    return crud_users.get_dashboard_stats()

# CRUD for client users (admin only)
@router.get("/sysadmin/user", response_model=List[UserOut])
def list_users(
    q: Optional[str] = Query(None, description="Filter by username/email/department"),
    current_admin: UserOut = Depends(get_current_admin_user)
):
    return crud_users.list_users(q=q)

@router.post("/sysadmin/user", response_model=UserOut, status_code=201)
def create_user_admin(user_in: UserCreate, current_admin: UserOut = Depends(get_current_admin_user)):
    return crud_users.create_user(user_in)

@router.put("/sysadmin/user/{username}", response_model=UserOut)
def update_user_admin(username: str, user_update: UserUpdate, current_admin: UserOut = Depends(get_current_admin_user)):
    return crud_users.update_user(username, user_update)

@router.delete("/sysadmin/user/{username}", status_code=204)
def delete_user_admin(username: str, current_admin: UserOut = Depends(get_current_admin_user)):
    crud_users.delete_user(username)
    return

# Requests (admin view/act)
@router.get("/sysadmin/user/requests", response_model=List[RequestOut])
def view_all_requests(current_admin: UserOut = Depends(get_current_admin_user)):
    return crud_requests.list_requests()

@router.put("/sysadmin/user/requests/{rid}", response_model=RequestOut)
def act_on_request(
    rid: str,
    update: RequestUpdate,
    current_admin: UserOut = Depends(get_current_admin_user)
):
    return crud_requests.update_request_status(rid, update, approver=current_admin.username)

# ---------- User endpoints ----------
@router.get("/user", response_model=UserOut)
def user_dashboard(current_user: UserOut = Depends(get_current_active_user)):
    return current_user

@router.get("/user/profile", response_model=UserOut)
def get_profile(current_user: UserOut = Depends(get_current_active_user)):
    return current_user

@router.put("/user/profile", response_model=UserOut)
def update_profile(
    update: UserUpdate,
    current_user: UserOut = Depends(get_current_active_user)
):
    # Restrict type/status change by normal user
    update.user_type = None
    update.status = None
    return crud_users.update_user(current_user.username, update)

# user creates request (password reset or new user create for a colleague, etc.)
@router.post("/user/requests", response_model=RequestOut, status_code=201)
def create_request(
    req: RequestCreate,
    current_user: UserOut = Depends(get_current_active_user)
):
    return crud_requests.create_request(req, requester=current_user.username)
