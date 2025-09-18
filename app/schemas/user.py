from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Dict, Literal

class UserBase(BaseModel):
    email: EmailStr
    department_name: str
    department_code: str
    dept_admin_email: EmailStr

class UserCreate(UserBase):
    username: str = Field(..., min_length=3)
    password: str = Field(..., min_length=6)
    status: Optional[Literal["active","inactive"]] = "active"
    user_type: Optional[Literal["admin","client"]] = "client"

class UserUpdate(BaseModel):
    password: Optional[str] = None
    email: Optional[EmailStr] = None
    department_name: Optional[str] = None
    department_code: Optional[str] = None
    dept_admin_email: Optional[EmailStr] = None
    status: Optional[Literal["active","inactive"]] = None
    user_type: Optional[Literal["admin","client"]] = None

class UserOut(UserBase):
    username: str
    password: str
    status: Literal["active","inactive"]
    user_type: Literal["admin","client"]

class Token(BaseModel):
    access_token: str
    token_type: str

class LoginInput(BaseModel):
    username: str
    password: str

class RequestCreate(BaseModel):
    type: Literal["password_reset","user_create"]
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    department_code: Optional[str] = None

class RequestUpdate(BaseModel):
    status: Literal["pending","approved","rejected"]

class RequestOut(BaseModel):
    id: str
    type: str
    username: str
    email: str
    department_code: str
    status: str
    created_at: str
    approved_by: str
    requester: str

class DashboardStats(BaseModel):
    total_users: int
    active_users: int
    inactive_users: int
    users_by_department: Dict[str,int]
