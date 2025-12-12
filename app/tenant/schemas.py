from pydantic import BaseModel, EmailStr
from typing import Optional


class TenantUserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None

class TenantUserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: Optional[str]
    is_active: bool
    class Config:
        from_attributes = True

class TenantUserUpdate(BaseModel):
    full_name: Optional[str]
    password: Optional[str]