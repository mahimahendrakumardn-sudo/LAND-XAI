import logging
from app.config import settings
from app.services.sms.base import SmsProvider
from app.services.sms.mock_provider import MockSmsProvider
from app.services.sms.real_provider import RealSmsProvider

logger = logging.getLogger(__name__)

def get_sms_provider() -> SmsProvider:
    """Returns the configured SMS Provider instance based on SMS_PROVIDER setting."""
    provider_name = (settings.sms_provider or "mock").lower().strip()
    if provider_name == "real":
        logger.info("Initializing Real SMS Provider")
        return RealSmsProvider()
    else:
        logger.info("Initializing Mock SMS Provider (Development/Simulation Mode)")
        return MockSmsProvider()
