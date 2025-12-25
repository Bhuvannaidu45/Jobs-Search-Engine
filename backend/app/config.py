"""
Configuration management for the AI Job Matching application.
Loads environment variables and provides application settings.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Keys
    openai_api_key: str
    serpapi_api_key: str
    
    # Model Configuration
    model_name: str = "gpt-4o"
    
    # File Upload Settings
    max_file_size_mb: int = 10
    allowed_extensions: list[str] = [".pdf", ".docx"]
    
    # CORS Settings
    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    # Job Search Settings
    max_jobs_to_return: int = 15
    search_timeout_seconds: int = 30
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
