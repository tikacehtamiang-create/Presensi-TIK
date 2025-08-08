from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.db.database import init_db, get_db

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# Set up CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
from app.api.v1.endpoints import auth, users, attendance, duty_schedules, mutations

@app.on_event("startup")
async def startup_event():
    """Initialize the database on startup."""
    await init_db()

@app.get("/")
async def root():
    return {"message": "Welcome to Presensi TIK Polres Aceh Tamiang API"}

# Mount API routers
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(users.router, prefix=settings.API_V1_STR)
app.include_router(attendance.router, prefix=settings.API_V1_STR)
app.include_router(duty_schedules.router, prefix=settings.API_V1_STR)
app.include_router(mutations.router, prefix=settings.API_V1_STR)