from pydantic_settings import BaseSettings
from os import getenv
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings): 
    CORE_DATABASE_URL: str = str(getenv("CORE_DATABASE_URL"))
    TENANT_DB_TEMPLATE_URL: str = str(getenv("TENANT_DB_TEMPLATE_URL"))
    DDL_CREATE_DB_URL: str = str(getenv("DDL_CREATE_DB_URL"))
    JWT_SECRET: str = str(getenv("JWT_SECRET"))
    JWT_ALGORITHM: str = str(getenv("JWT_ALGORITHM"))
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

settings = Settings()    