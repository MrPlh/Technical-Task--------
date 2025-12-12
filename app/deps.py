from fastapi import Header, HTTPException, Depends, Security
from starlette import status
from typing import Optional
from sqlalchemy.orm import Session
from app.tenant_manager import get_tenant_engine
from app.core.database import SessionLocal as CoreSessionLocal
from sqlalchemy.orm import sessionmaker
from app.auth import decode_access_token
from app.auth import oauth2_scheme
from app.core import models

def get_core_db():
    db = CoreSessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_tenant_db(x_tenant: Optional[str] = Header(None)):
    if not x_tenant:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="X-TENANT header required for tenant endpoints")
    engine = get_tenant_engine(x_tenant)
    SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
security = HTTPBearer()

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_core_db)):

    try:
        payload = decode_access_token(token)
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )
    user = db.query(models.CoreUser).filter(models.CoreUser.id == int(user_id)).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    return user