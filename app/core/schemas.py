from pydantic import BaseModel, EmailStr

class CoreUserCreate(BaseModel):
    email: EmailStr
    password: str

class CoreUserOut(BaseModel):
    id: int
    email: EmailStr
    is_active: bool
    class Config:
        from_attributes = True

class OrgCreate(BaseModel):
    name: str

class OrgOut(BaseModel):
    id: int
    name: str
    db_name: str
    owner_id: int
    class Config:
        from_attributes = True