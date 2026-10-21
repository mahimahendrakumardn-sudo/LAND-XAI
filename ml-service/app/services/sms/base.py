from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from pydantic import BaseModel
import datetime

class SmsResult(BaseModel):
    success: bool
    status: str  # "SIMULATED", "SENT", "FAILED"
    provider: str
    provider_message_id: str
    recipient_phone: str
    recipient_name: Optional[str] = None
    message: str
    simulated: bool
    sent_at: str
    error_message: Optional[str] = None

class SmsProvider(ABC):
    """Abstract interface for SMS notification providers."""
    
    @abstractmethod
    def send_sms(
        self,
        to_phone: str,
        message: str,
        recipient_name: Optional[str] = None,
        alert_id: Optional[int] = None
    ) -> SmsResult:
        pass
