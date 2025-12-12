from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import declarative_base

TenantBase = declarative_base()

class TenantUser(TenantBase):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)