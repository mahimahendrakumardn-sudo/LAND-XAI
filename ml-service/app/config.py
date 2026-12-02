from pydantic_settings import BaseSettings
from typing import Optional

import os
from pathlib import Path

_base_dir = Path(__file__).resolve().parent.parent
_root_dir = _base_dir.parent
_env_files = [
    str(_base_dir / ".env"),
    str(_root_dir / ".env")
]

class Settings(BaseSettings):
    # Database
    postgres_host: str = 'localhost'
    postgres_port: int = 5432
    postgres_db: str = 'landxai'
    postgres_user: str = 'landxai'
    postgres_password: str = 'landxai'
    
    # ML Service
    ml_service_port: int = 8000
    
    # AI Assistant (optional)
    openai_api_key: Optional[str] = None

    # Module 19 Alert & SMS Notification
    alert_mode: str = 'demo'
    sms_provider: str = 'mock'
    sms_channel: str = 'whatsapp'
    textbee_api_key: Optional[str] = None
    textbee_device_id: Optional[str] = None
    demo_alert_phone_number: Optional[str] = None
    sms_api_key: Optional[str] = None
    sms_api_secret: Optional[str] = None
    sms_sender_id: Optional[str] = None
    max_alert_distance_km: float = 25.0
    min_alert_confidence: float = 0.70
    min_persistence_count: int = 2
    
    # Paths
    model_artifacts_dir: str = './models'
    data_dir: str = './data'
    
    @property
    def database_url(self) -> str:
        return f'postgresql://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}'
    
    @property
    def ai_available(self) -> bool:
        return self.openai_api_key is not None and self.openai_api_key != '' and self.openai_api_key != 'YOUR_REPLACEMENT_KEY'
    
    class Config:
        env_file = tuple(_env_files)
        case_sensitive = False
        extra = 'ignore'

settings = Settings()
