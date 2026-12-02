import re
import uuid
import logging
import datetime
import httpx
from typing import Optional, List
from app.services.sms.base import SmsProvider, SmsResult
from app.config import settings

logger = logging.getLogger(__name__)

class TextBeeSmsProvider(SmsProvider):
    """
    Physical SIM SMS Provider using TextBee Android Gateway (100% Free).
    Sends SMS directly through the user's Android phone SIM card and recharge plan.
    """

    def __init__(self, api_key: Optional[str] = None, device_id: Optional[str] = None):
        self.api_key = api_key or getattr(settings, 'textbee_api_key', None) or ""
        self.device_id = device_id or getattr(settings, 'textbee_device_id', None) or ""
        self.base_url = "https://api.textbee.dev/api/v1"

    def _format_phone(self, phone: str) -> str:
        """Normalizes Indian phone numbers to E.164 (+91XXXXXXXXXX)."""
        digits = re.sub(r"\D", "", phone)
        if len(digits) == 10:
            return f"+91{digits}"
        if digits.startswith("91") and len(digits) == 12:
            return f"+{digits}"
        return f"+{digits}" if not phone.startswith("+") else phone

    def send_sms(
        self,
        to_phone: str,
        message: str,
        recipient_name: Optional[str] = None,
        alert_id: Optional[int] = None
    ) -> SmsResult:
        if not self.api_key or not self.api_key.strip():
            logger.warning("TextBee API key is not configured.")
            return SmsResult(
                success=False,
                status="FAILED",
                provider="textbee",
                provider_message_id="",
                recipient_phone=to_phone,
                recipient_name=recipient_name,
                message=message,
                simulated=False,
                sent_at=datetime.datetime.utcnow().isoformat() + "Z",
                error_message="TEXTBEE_API_KEY is not configured in .env"
            )

        formatted_number = self._format_phone(to_phone)
        headers = {
            "x-api-key": self.api_key.strip(),
            "Content-Type": "application/json"
        }

        # Build endpoint: device-specific if device_id is provided, otherwise generic gateway
        if self.device_id and self.device_id.strip():
            url = f"{self.base_url}/gateway/devices/{self.device_id.strip()}/send-sms"
        else:
            url = f"{self.base_url}/gateway/send-sms"

        payload = {
            "recipients": [formatted_number],
            "message": message[:160]
        }

        try:
            with httpx.Client(timeout=20.0) as client:
                resp = client.post(url, headers=headers, json=payload)
                data = resp.json()

            if resp.status_code in [200, 201] and data.get("success", True):
                batch_id = data.get("data", {}).get("smsBatchId", uuid.uuid4().hex[:10].upper())
                logger.info(f"TextBee SMS sent successfully via physical SIM: batch={batch_id} to {formatted_number}")
                return SmsResult(
                    success=True,
                    status="SENT",
                    provider="textbee_physical_sim",
                    provider_message_id=str(batch_id),
                    recipient_phone=formatted_number,
                    recipient_name=recipient_name,
                    message=message,
                    simulated=False,
                    sent_at=datetime.datetime.utcnow().isoformat() + "Z"
                )
            else:
                err_msg = data.get("message") or str(data)
                logger.error(f"TextBee gateway error: {err_msg}")
                return SmsResult(
                    success=False,
                    status="FAILED",
                    provider="textbee_physical_sim",
                    provider_message_id="",
                    recipient_phone=formatted_number,
                    recipient_name=recipient_name,
                    message=message,
                    simulated=False,
                    sent_at=datetime.datetime.utcnow().isoformat() + "Z",
                    error_message=str(err_msg)
                )
        except Exception as e:
            logger.error(f"TextBee HTTP request error: {e}")
            return SmsResult(
                success=False,
                status="FAILED",
                provider="textbee_physical_sim",
                provider_message_id="",
                recipient_phone=formatted_number,
                recipient_name=recipient_name,
                message=message,
                simulated=False,
                sent_at=datetime.datetime.utcnow().isoformat() + "Z",
                error_message=str(e)
            )
