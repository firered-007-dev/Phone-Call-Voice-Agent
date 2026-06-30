# app/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    # Core Infrastructure
    PORT: int = 8000
    PUBLIC_BASE_URL: Optional[str] = None
    
    # Database Connection (Defaults to empty string to prevent build-time crashes)
    DATABASE_URL: str = ""
    
    # OpenAI Realtime Configurations
    OPENAI_API_KEY: str = ""
    OPENAI_REALTIME_MODEL: str = "gpt-4o-realtime-preview-2024-10-01"
    OPENAI_VOICE: str = "ash"
    
    # Telephony Integrations
    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    TWILIO_PHONE_NUMBER: str = ""
    HUMAN_TRANSFER_NUMBER: str = ""

    # Tell Pydantic to read from .env locally, and ignore any extra cloud variables
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8", 
        extra="ignore"
    )

settings = Settings()