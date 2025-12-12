import sqlalchemy
from sqlalchemy import text
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.settings import settings
from app.tenant.models import TenantBase, TenantUser

TENANT_ENGINES: dict[str, sqlalchemy.engine.Engine] = {}


def create_tenant_database(db_name: str):
    engine = create_engine(settings.DDL_CREATE_DB_URL)
    conn = engine.connect()
    conn = conn.execution_options(isolation_level="AUTOCOMMIT")

    exists = conn.execute(text("SELECT 1 FROM pg_database WHERE datname=:dn"), {"dn": db_name}).scalar()
    if not exists:
        conn.execute(text(f'CREATE DATABASE "{db_name}"'))
    conn.close()
    engine.dispose()

    tenant_url = settings.TENANT_DB_TEMPLATE_URL.format(db_name=db_name)
    tenant_engine = create_engine(tenant_url)
    TenantBase.metadata.create_all(bind=tenant_engine)
    TENANT_ENGINES[db_name] = tenant_engine
    
    return tenant_engine


def get_tenant_engine(db_name: str):
    if db_name in TENANT_ENGINES:
        return TENANT_ENGINES[db_name]
    tenant_url = settings.TENANT_DB_TEMPLATE_URL.format(db_name=db_name)
    engine = create_engine(tenant_url)
    TENANT_ENGINES[db_name] = engine
    return engine