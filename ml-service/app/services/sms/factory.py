import logging
from app.config import settings
from app.services.sms.base import SmsProvider
from app.services.sms.mock_provider import MockSmsProvider
from app.services.sms.real_provider import RealSmsProvider
from app.services.sms.textbee_provider import TextBeeSmsProvider
from app.services.sms.adb_provider import AdbUsbSmsProvider

logger = logging.getLogger(__name__)

def get_sms_provider() -> SmsProvider:
    """Returns the configured SMS Provider instance based on SMS_PROVIDER setting."""
    provider_name = (settings.sms_provider or "mock").lower().strip()
    if provider_name in ["usb", "realme", "adb", "physical_sim"]:
        logger.info("Initializing Realme USB Physical SIM SMS Provider (ADB)")
        return AdbUsbSmsProvider()
    elif provider_name in ["textbee", "android"]:
        logger.info("Initializing TextBee Android Physical SIM SMS Provider")
        return TextBeeSmsProvider()
    elif provider_name == "real":
        # Check if textbee_api_key is set as primary real provider
        if getattr(settings, 'textbee_api_key', None):
            logger.info("Initializing TextBee SMS Provider via settings")
            return TextBeeSmsProvider()
        logger.info("Initializing Real SMS Provider (Twilio/Fast2SMS)")
        return RealSmsProvider()
    else:
        logger.info("Initializing Mock SMS Provider (Development/Simulation Mode)")
        return MockSmsProvider()
