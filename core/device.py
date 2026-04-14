import time
from typing import Optional

import uiautomator2 as u2


class AndroidDevice:
    def __init__(self, serial: Optional[str] = None) -> None:
        """
        Initialize device connection via uiautomator2.
        If serial is None, uiautomator2 connects to the default device.
        """
        self.d = u2.connect(serial) if serial else u2.connect()

    def is_device_ready(self) -> bool:
        """Quick health check for the connected device."""
        try:
            _ = self.d.info
            return True
        except Exception:
            return False

    def safe_click(
        self,
        *,
        text: Optional[str] = None,
        resource_id: Optional[str] = None,
        timeout: float = 5.0,
    ) -> bool:
        """
        Safely click an element after checking existence.
        Priority: text -> resource-id.
        """
        selector = None
        if text:
            selector = self.d(text=text)
        elif resource_id:
            selector = self.d(resourceId=resource_id)
        else:
            raise ValueError("safe_click requires either 'text' or 'resource_id'.")

        if not selector.exists(timeout=timeout):
            return False

        selector.click()
        time.sleep(1)
        return True

    def safe_input(
        self,
        value: str,
        *,
        text: Optional[str] = None,
        resource_id: Optional[str] = None,
        clear_first: bool = True,
        timeout: float = 5.0,
    ) -> bool:
        """
        Safely input text after checking element existence.
        """
        selector = None
        if text:
            selector = self.d(text=text)
        elif resource_id:
            selector = self.d(resourceId=resource_id)
        else:
            raise ValueError("safe_input requires either 'text' or 'resource_id'.")

        if not selector.exists(timeout=timeout):
            return False

        selector.click()
        if clear_first:
            selector.clear_text()
        selector.set_text(value)
        time.sleep(1)
        return True
