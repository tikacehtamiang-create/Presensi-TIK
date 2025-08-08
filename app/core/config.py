from typing import List, Union
from pydantic import BaseSettings, AnyHttpUrl
from pathlib import Path

class Settings(BaseSettings):
    PROJECT_NAME: str = "Presensi TIK Polres Aceh Tamiang"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "your-secret-key-here"  # Change in production
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []
    
    # Database
    SQLITE_DB_PATH: str = str(Path(__file__).parent.parent.parent / "presensi.db")
    DATABASE_URL: str = f"sqlite+aiosqlite:///{SQLITE_DB_PATH}"
    
    # Time settings
    REGULAR_SHIFT_START: str = "08:00"  # Regular attendance start time
    REGULAR_SHIFT_END: str = "16:00"    # Regular attendance end time
    DUTY_SHIFT_HOURS: int = 24          # Duration of duty shift in hours
    
    class Config(BaseSettings.Config):
        case_sensitive = True

settings = Settings()