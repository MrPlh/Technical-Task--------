from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from starlette import status
from app.core import models, schemas
from app.core.database import CoreBase, engine
from app.deps import get_core_db, get_current_user
from app.auth import hash_password, verify_password, create_access_token
from app.tenant_manager import create_tenant_database
from app.settings import settings 

 
router = APIRouter(prefix="/api", tags=["core"])

CoreBase.metadata.create_all(bind=engine)

@router.post('/auth/register', response_model=schemas.CoreUserOut)
def register(user_in: schemas.CoreUserCreate, db: Session = Depends(get_core_db)):
    user = db.query(models.CoreUser).filter(models.CoreUser.email == user_in.email).first()
    if user:
        raise HTTPException(status_code=400, detail='Email already registered')
    hashed = hash_password(user_in.password)
    new = models.CoreUser(email=user_in.email, hashed_password=hashed)
    db.add(new)
    db.commit()
    db.refresh(new)
    return new
 

@router.post('/auth/login')
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_core_db)):

    user = db.query(models.CoreUser).filter(
        models.CoreUser.email == form_data.username
    ).first()
    
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Invalid credentials',
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(
        data={"sub": str(user.id), "scope": "core"}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.post('/organizations', response_model=schemas.OrgOut, status_code=status.HTTP_201_CREATED)
def create_org(org_in: schemas.OrgCreate, current_user: models.CoreUser = Depends(get_current_user), db: Session = Depends(get_core_db)):
    owner_id = current_user.id
    
    existing = db.query(models.Organization).filter(
        models.Organization.name == org_in.name
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Organization with this name already exists'
        )
    db_name = f"tenant_{org_in.name.lower().replace(' ', '_')}"

    new_org = models.Organization(
        name=org_in.name,
        db_name=db_name,
        owner_id=owner_id
    )
    
    db.add(new_org)
    db.commit()
    db.refresh(new_org)
    try:
        create_tenant_database(db_name)
    except Exception as e:
        db.delete(new_org)
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create tenant database: {str(e)}"
        )
    return new_org