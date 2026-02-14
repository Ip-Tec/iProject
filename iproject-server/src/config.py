"""
Configuration settings for iProject Server
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://iproject:iproject123@localhost:5432/iproject"
    
    # JWT
    JWT_SECRET: str = "change-this-secret-key-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 8
    
    # Server
    SERVER_HOST: str = "0.0.0.0"
    SERVER_PORT: int = 8000
    WS_PORT: int = 8001
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]
    
    # Storage
    SCREENSHOT_STORAGE_PATH: str = "./storage/screenshots"
    MAX_SCREENSHOT_SIZE_MB: int = 5
    SCREENSHOT_RETENTION_DAYS: int = 30
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/iproject.log"
    
    # RustDesk (optional)
    RUSTDESK_SERVER_URL: str = ""
    RUSTDESK_API_KEY: str = ""
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
