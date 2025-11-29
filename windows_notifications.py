"""windows notification system for flight status changes."""

import logging
import platform
from typing import Optional

from models import FlightStateChangeEvent
from notifications import NotificationHandler


logger = logging.getLogger(__name__)


class WindowsNotifier(NotificationHandler):
    """handles windows toast notifications for flight changes."""
    
    def __init__(self):
        """initialize windows notifier."""
        self._can_notify = False
        self._toaster = None
        
        # check if running on windows
        if platform.system() != "Windows":
            logger.info("windows notifications not available on this platform")
            return
        
        # try to import windows toast notification library
        try:
            from win10toast import ToastNotifier
            self._toaster = ToastNotifier()
            self._can_notify = True
            logger.info("windows notifications enabled")
        except ImportError:
            logger.warning("win10toast not installed - windows notifications disabled")
            logger.warning("install with: pip install win10toast")
    
    def send_notification(self, event: FlightStateChangeEvent):
        """
        send windows toast notification.
        
        args:
            event: flight state change event
        """
        if not self._can_notify or not self._toaster:
            return
        
        try:
            title = f"FLIGHT {event.flight_info.ident} - {event.change_type.value.upper()}"
            message = event.message
            
            # show notification (non-blocking, duration 5 seconds)
            self._toaster.show_toast(
                title=title,
                msg=message,
                duration=5,
                threaded=True
            )
            logger.debug(f"windows notification sent for {event.flight_info.ident}")
        except Exception as e:
            logger.error(f"failed to send windows notification: {e}")
    
    def is_available(self) -> bool:
        """
        check if windows notifications are available.
        
        returns:
            true if notifications can be sent
        """
        return self._can_notify
