from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    PORT: int = 8000
    PUBLIC_BASE_URL: str
    
    DATABASE_URL: str
    
    OPENAI_API_KEY: str
    OPENAI_REALTIME_MODEL: str = "gpt-realtime"
    OPENAI_VOICE: str = "marin"
    
    TWILIO_ACCOUNT_SID: str
    TWILIO_AUTH_TOKEN: str
    TWILIO_PHONE_NUMBER: str
    HUMAN_TRANSFER_NUMBER: str

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()