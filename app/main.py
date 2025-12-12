from fastapi import FastAPI, Request, Depends, Header
from app.core.routers import router as core_router

app = FastAPI()
app.include_router(core_router)
