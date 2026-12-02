import re
import os
import time
import uuid
import logging
import datetime
import subprocess
from typing import Optional
from app.services.sms.base import SmsProvider, SmsResult

logger = logging.getLogger(__name__)

ADB_PATH = r"C:\Users\Admin\.gemini\antigravity\scratch\platform-tools\adb.exe"

class AdbUsbSmsProvider(SmsProvider):
    """
    Physical SIM SMS Provider using connected Realme 11x 5G via USB.
    Dispatches real SMS messages directly through the phone's physical SIM recharge plan!
    """

    def __init__(self, adb_path: Optional[str] = None):
        self.adb_path = adb_path or ADB_PATH

    def _get_connected_devices(self) -> list:
        try:
            res = subprocess.run([self.adb_path, "devices"], capture_output=True, text=True, timeout=12)
            lines = res.stdout.strip().splitlines()[1:]
            devices = [line.split()[0] for line in lines if "\tdevice" in line]
            return devices
        except Exception as e:
            logger.error(f"Error checking ADB devices: {e}")
            return []

    def _format_phone(self, phone: str) -> str:
        digits = re.sub(r"\D", "", phone)
        if len(digits) == 10:
            return digits
        if digits.startswith("91") and len(digits) == 12:
            return digits[2:]
        return digits

    def send_sms(
        self,
        to_phone: str,
        message: str,
        recipient_name: Optional[str] = None,
        alert_id: Optional[int] = None
    ) -> SmsResult:
        clean_phone = self._format_phone(to_phone)
        devices = self._get_connected_devices()

        if not devices:
            logger.warning("No authorized Android phone detected via USB.")
            return SmsResult(
                success=False,
                status="FAILED",
                provider="realme_usb_physical_sim",
                provider_message_id="",
                recipient_phone=clean_phone,
                recipient_name=recipient_name,
                message=message,
                simulated=False,
                sent_at=datetime.datetime.utcnow().isoformat() + "Z",
                error_message="Realme 11x 5G phone not detected as authorized device. Connect USB cable and tap 'Allow'."
            )

        target_device = devices[0]
        # Clean message text of any special characters that could break shell quoting
        safe_message = (
            message.replace('"', '')
            .replace("'", "")
            .replace("[", "")
            .replace("]", "")
            .replace("\n", " ")
            .strip()[:155]
        )

        try:
            # 1. Wake screen, dismiss keyguard, and send Home to ensure clean full-screen launch
            subprocess.run([self.adb_path, "-s", target_device, "shell", "input keyevent 224"], capture_output=True, timeout=4)
            subprocess.run([self.adb_path, "-s", target_device, "shell", "wm dismiss-keyguard"], capture_output=True, timeout=4)
            subprocess.run([self.adb_path, "-s", target_device, "shell", "input keyevent 3"], capture_output=True, timeout=4)
            time.sleep(0.4)

            # 2. Launch SENDTO intent in Realme built-in Messaging app with safely quoted body
            intent_shell_str = f"am start -a android.intent.action.SENDTO -d sms:{clean_phone} --es sms_body '{safe_message}'"
            subprocess.run([self.adb_path, "-s", target_device, "shell", intent_shell_str], capture_output=True, timeout=8)
            time.sleep(1.5)

            # 3. Tap Send button (Realme 11x 5G standard send coordinate: 972, 2184)
            tap_cmd = [self.adb_path, "-s", target_device, "shell", "input tap 972 2184"]
            subprocess.run(tap_cmd, capture_output=True, timeout=5)

            msg_id = f"REALME-{uuid.uuid4().hex[:8].upper()}"
            logger.info(f"Physical SIM SMS dispatched via Realme 11x 5G: id={msg_id} to {clean_phone}")
            return SmsResult(
                success=True,
                status="SENT",
                provider="realme_usb_physical_sim",
                provider_message_id=msg_id,
                recipient_phone=clean_phone,
                recipient_name=recipient_name,
                message=message,
                simulated=False,
                sent_at=datetime.datetime.utcnow().isoformat() + "Z"
            )
        except Exception as e:
            logger.error(f"Error dispatching SMS via Realme USB: {e}")
            return SmsResult(
                success=False,
                status="FAILED",
                provider="realme_usb_physical_sim",
                provider_message_id="",
                recipient_phone=clean_phone,
                recipient_name=recipient_name,
                message=message,
                simulated=False,
                sent_at=datetime.datetime.utcnow().isoformat() + "Z",
                error_message=str(e)
            )
