from contextlib import asynccontextmanager
from fastapi import FastAPI
from src.api.routes import router
from src.storage.database import Base, engine
from src.storage import models

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(
    title="VoxGuard",
    description="AI Voice Agent Safety and Compliance Monitoring System",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(router)

@app.get("/")
def home():
    return {"project": "VoxGuard", "status": "running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
