import re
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
    Production SMS provider supporting:
    1. Fast2SMS (Indian Mobile SMS Gateway - supports free testing)
    2. Twilio (International SMS Gateway)
    
    Falls back gracefully if credentials are not configured.
    """

    def __init__(self):
        self.api_key = settings.sms_api_key
        self.api_secret = settings.sms_api_secret
        self.sender_id = settings.sms_sender_id or "LANDXAI"

    def _clean_phone(self, phone: str) -> str:
        """Strips non-digit characters and normalizes 10-digit Indian phone numbers."""
        digits = re.sub(r"\D", "", phone)
        if len(digits) > 10 and digits.startswith("91"):
            digits = digits[2:]
        return digits

    def send_sms(
        self,
        to_phone: str,
        message: str,
        recipient_name: Optional[str] = None,
        alert_id: Optional[int] = None
    ) -> SmsResult:
        if not self.api_key or not self.api_key.strip():
            logger.warning("Real SMS Provider selected but SMS_API_KEY is not configured in .env. Falling back to simulation.")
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
                error_message="SMS_API_KEY is not configured in .env"
            )

        clean_number = self._clean_phone(to_phone)
        if len(clean_number) != 10:
            logger.error(f"Invalid phone number format for real SMS dispatch: {to_phone}")
            return SmsResult(
                success=False,
                status="FAILED",
                provider="validation",
                provider_message_id="",
                recipient_phone=to_phone,
                recipient_name=recipient_name,
                message=message,
                simulated=False,
                sent_at=datetime.datetime.utcnow().isoformat() + "Z",
                error_message=f"Phone number '{to_phone}' must be a valid 10-digit mobile number."
            )

        # Dispatch via Twilio if both SID (api_key) and Auth Token (api_secret) are provided
        if self.api_key.startswith("AC") and self.api_secret:
            channel = getattr(settings, 'sms_channel', 'whatsapp').lower().strip()
            if channel == "whatsapp":
                return self._send_via_twilio_whatsapp(clean_number, message, recipient_name)
            return self._send_via_twilio(clean_number, message, recipient_name)

        # Default Indian Gateway: Fast2SMS
        return self._send_via_fast2sms(clean_number, message, recipient_name)

    def _send_via_fast2sms(self, clean_number: str, message: str, recipient_name: Optional[str]) -> SmsResult:
        """Dispatches SMS via Fast2SMS Indian SMS Gateway API."""
        url = "https://www.fast2sms.com/dev/bulkV2"
        headers = {
            "authorization": self.api_key.strip(),
            "Content-Type": "application/json"
        }
        payload = {
            "route": "q",
            "message": message[:159],  # SMS 160-char limit
            "language": "english",
            "flash": 0,
            "numbers": clean_number
        }

        try:
            with httpx.Client(timeout=12.0) as client:
                resp = client.post(url, headers=headers, json=payload)
                data = resp.json()

            if resp.status_code == 200 and data.get("return") is True:
                req_id = data.get("request_id", uuid.uuid4().hex[:10].upper())
                logger.info(f"Fast2SMS dispatched successfully to {clean_number}: req_id={req_id}")
                return SmsResult(
                    success=True,
                    status="SENT",
                    provider="fast2sms",
                    provider_message_id=str(req_id),
                    recipient_phone=clean_number,
                    recipient_name=recipient_name,
                    message=message,
                    simulated=False,
                    sent_at=datetime.datetime.utcnow().isoformat() + "Z"
                )
            else:
                err_msg = str(data.get("message", ["Unknown Fast2SMS error"]))
                logger.error(f"Fast2SMS gateway error: {err_msg}")
                return SmsResult(
                    success=False,
                    status="FAILED",
                    provider="fast2sms",
                    provider_message_id="",
                    recipient_phone=clean_number,
                    recipient_name=recipient_name,
                    message=message,
                    simulated=False,
                    sent_at=datetime.datetime.utcnow().isoformat() + "Z",
                    error_message=err_msg
                )
        except Exception as e:
            logger.error(f"Fast2SMS HTTP request error: {e}")
            return SmsResult(
                success=False,
                status="FAILED",
                provider="fast2sms",
                provider_message_id="",
                recipient_phone=clean_number,
                recipient_name=recipient_name,
                message=message,
                simulated=False,
                sent_at=datetime.datetime.utcnow().isoformat() + "Z",
                error_message=str(e)
            )

    def _send_via_twilio(self, clean_number: str, message: str, recipient_name: Optional[str]) -> SmsResult:
        """Dispatches SMS via Twilio API."""
        account_sid = self.api_key.strip()
        auth_token = self.api_secret.strip()
        from_number = self.sender_id or "+1234567890"
        to_full = f"+91{clean_number}"

        url = f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Messages.json"
        data = {
            "To": to_full,
            "From": from_number,
            "Body": message
        }

        try:
            with httpx.Client(timeout=12.0) as client:
                resp = client.post(url, auth=(account_sid, auth_token), data=data)
                res_data = resp.json()

            if resp.status_code in [200, 201]:
                sid = res_data.get("sid", uuid.uuid4().hex[:10].upper())
                logger.info(f"Twilio SMS dispatched successfully: sid={sid}")
                return SmsResult(
                    success=True,
                    status="SENT",
                    provider="twilio",
                    provider_message_id=sid,
                    recipient_phone=to_full,
                    recipient_name=recipient_name,
                    message=message,
                    simulated=False,
                    sent_at=datetime.datetime.utcnow().isoformat() + "Z"
                )
            else:
                err = res_data.get("message", "Twilio dispatch error")
                logger.error(f"Twilio API error: {err}")
                return SmsResult(
                    success=False,
                    status="FAILED",
                    provider="twilio",
                    provider_message_id="",
                    recipient_phone=to_full,
                    recipient_name=recipient_name,
                    message=message,
                    simulated=False,
                    sent_at=datetime.datetime.utcnow().isoformat() + "Z",
                    error_message=err
                )
        except Exception as e:
            logger.error(f"Twilio HTTP request error: {e}")
            return SmsResult(
                success=False,
                status="FAILED",
                provider="twilio",
                provider_message_id="",
                recipient_phone=to_full,
                recipient_name=recipient_name,
                message=message,
                simulated=False,
                sent_at=datetime.datetime.utcnow().isoformat() + "Z",
                error_message=str(e)
            )

    def _send_via_twilio_whatsapp(self, clean_number: str, message: str, recipient_name: Optional[str]) -> SmsResult:
        """Dispatches real-time early warning alert via Twilio WhatsApp Sandbox (100% Free on Trial)."""
        account_sid = self.api_key.strip()
        auth_token = self.api_secret.strip()
        
        # Use account's configured Twilio number or default to the assigned WhatsApp trial number (+17372508034)
        raw_from = (self.sender_id or "+17372508034").strip()
        if not raw_from.startswith("whatsapp:"):
            from_whatsapp = f"whatsapp:{raw_from}"
        else:
            from_whatsapp = raw_from
            
        to_whatsapp = f"whatsapp:+91{clean_number}"

        url = f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Messages.json"
        data = {
            "To": to_whatsapp,
            "From": from_whatsapp,
            "Body": message
        }

        try:
            with httpx.Client(timeout=15.0) as client:
                resp = client.post(url, auth=(account_sid, auth_token), data=data)
                res_data = resp.json()

            if resp.status_code in [200, 201]:
                sid = res_data.get("sid", uuid.uuid4().hex[:10].upper())
                logger.info(f"Twilio WhatsApp alert dispatched successfully to {to_whatsapp}: sid={sid}")
                return SmsResult(
                    success=True,
                    status="SENT",
                    provider="twilio_whatsapp",
                    provider_message_id=sid,
                    recipient_phone=to_whatsapp,
                    recipient_name=recipient_name,
                    message=message,
                    simulated=False,
                    sent_at=datetime.datetime.utcnow().isoformat() + "Z"
                )
            else:
                err = res_data.get("message", "Twilio WhatsApp dispatch error")
                logger.error(f"Twilio WhatsApp API error: {err}")
                return SmsResult(
                    success=False,
                    status="FAILED",
                    provider="twilio_whatsapp",
                    provider_message_id="",
                    recipient_phone=to_whatsapp,
                    recipient_name=recipient_name,
                    message=message,
                    simulated=False,
                    sent_at=datetime.datetime.utcnow().isoformat() + "Z",
                    error_message=err
                )
        except Exception as e:
            logger.error(f"Twilio WhatsApp request error: {e}")
            return SmsResult(
                success=False,
                status="FAILED",
                provider="twilio_whatsapp",
                provider_message_id="",
                recipient_phone=to_whatsapp,
                recipient_name=recipient_name,
                message=message,
                simulated=False,
                sent_at=datetime.datetime.utcnow().isoformat() + "Z",
                error_message=str(e)
            )

