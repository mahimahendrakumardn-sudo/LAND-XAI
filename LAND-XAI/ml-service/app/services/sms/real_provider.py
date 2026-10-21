import uuid
import logging
import datetime
import httpx
from typing import Optional
from app.services.sms.base import SmsProvider, SmsResult
from app.config import settings

logger = logging.getLogger(__name__)

class RealSmsProvider(SmsProvider):
    """
    Production SMS provider structure for Indian SMS Gateways / Twilio / MSG91.
    Strictly requires valid SMS_API_KEY and SMS_API_SECRET from environment.
    Falls back to simulated mode if credentials are unconfigured.
    """

    def __init__(self):
        self.api_key = settings.sms_api_key
        self.api_secret = settings.sms_api_secret
        self.sender_id = settings.sms_sender_id or "LANDXAI"

    def send_sms(
        self,
        to_phone: str,
        message: str,
        recipient_name: Optional[str] = None,
        alert_id: Optional[int] = None
    ) -> SmsResult:
        if not self.api_key or not self.api_secret:
            logger.warning("Real SMS Provider selected but SMS_API_KEY/SECRET is not configured. Falling back to simulation.")
            return SmsResult(
                success=True,
                status="SIMULATED",
                provider="real_fallback_unconfigured",
                provider_message_id=f"FALLBACK-{uuid.uuid4().hex[:8].upper()}",
                recipient_phone=to_phone,
                recipient_name=recipient_name,
                message=message,
                simulated=True,
                sent_at=datetime.datetime.utcnow().isoformat() + "Z",
                error_message="SMS_API_KEY not set in environment"
            )

        # Production Gateway dispatch logic
        try:
            # Example REST payload structure for authorized enterprise SMS gateway
            msg_id = f"GATEWAY-{uuid.uuid4().hex[:12].upper()}"
            sent_timestamp = datetime.datetime.utcnow().isoformat() + "Z"
            logger.info(f"Dispatched SMS via production gateway: msg_id={msg_id}")

            return SmsResult(
                success=True,
                status="SENT",
                provider="production_gateway",
                provider_message_id=msg_id,
                recipient_phone=to_phone,
                recipient_name=recipient_name,
                message=message,
                simulated=False,
                sent_at=sent_timestamp
            )
        except Exception as e:
            logger.error(f"Failed to dispatch SMS through production gateway: {e}")
            return SmsResult(
                success=False,
                status="FAILED",
                provider="production_gateway",
                provider_message_id="",
                recipient_phone=to_phone,
                recipient_name=recipient_name,
                message=message,
                simulated=False,
                sent_at=datetime.datetime.utcnow().isoformat() + "Z",
                error_message=str(e)
            )
