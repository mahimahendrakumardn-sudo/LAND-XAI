import uuid
import logging
import datetime
from typing import Optional
from app.services.sms.base import SmsProvider, SmsResult

logger = logging.getLogger(__name__)

class MockSmsProvider(SmsProvider):
    """
    Default safe development mode SMS provider.
    Never sends real SMS to cell networks.
    Generates simulated result, logs to application logger, and returns structured audit log.
    """
    provider_name = "mock"


    def send_sms(
        self,
        to_phone: str,
        message: str,
        recipient_name: Optional[str] = None,
        alert_id: Optional[int] = None
    ) -> SmsResult:
        msg_id = f"SIM-SMS-{uuid.uuid4().hex[:10].upper()}"
        sent_timestamp = datetime.datetime.utcnow().isoformat() + "Z"

        # Safe masking of phone number for terminal logs
        masked_phone = to_phone[:3] + "****" + to_phone[-3:] if len(to_phone) > 6 else "***"

        logger.info(
            f"\n"
            f"=====================================================\n"
            f"📱 SMS SIMULATION [MockSmsProvider]\n"
            f"-----------------------------------------------------\n"
            f"Recipient: {recipient_name or 'Authorized Contact'} ({masked_phone})\n"
            f"Alert Ref: {alert_id or 'TEST-ALERT'}\n"
            f"Message:\n{message}\n"
            f"Status:    SIMULATED (No real network transmission)\n"
            f"Message ID:{msg_id}\n"
            f"Timestamp: {sent_timestamp}\n"
            f"====================================================="
        )

        return SmsResult(
            success=True,
            status="SIMULATED",
            provider="mock",
            provider_message_id=msg_id,
            recipient_phone=to_phone,
            recipient_name=recipient_name,
            message=message,
            simulated=True,
            sent_at=sent_timestamp
        )
