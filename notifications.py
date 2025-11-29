"""notification system for flight state changes."""

import logging
from abc import ABC, abstractmethod
from datetime import datetime

from models import FlightStateChangeEvent, StateChange


logger = logging.getLogger(__name__)


class NotificationHandler(ABC):
    """abstract base class for notification handlers."""
    
    @abstractmethod
    def send_notification(self, event: FlightStateChangeEvent):
        """
        send notification for state change event.
        
        args:
            event: flight state change event to notify about
        """
        pass


class ConsoleNotificationHandler(NotificationHandler):
    """notification handler that outputs to console with colors."""
    
    # ansi color codes for terminal output
    COLORS = {
        StateChange.TAKEOFF: "\033[92m",      # green
        StateChange.LANDING: "\033[94m",      # blue
        StateChange.DELAY: "\033[93m",        # yellow
        StateChange.AHEAD_OF_SCHEDULE: "\033[96m",  # cyan
        StateChange.CANCELLED: "\033[91m",    # red
        StateChange.DIVERTED: "\033[95m",     # magenta
    }
    RESET = "\033[0m"
    BOLD = "\033[1m"
    
    def __init__(self, use_colors: bool = True):
        """
        initialize console notification handler.
        
        args:
            use_colors: whether to use ansi color codes in output
        """
        self._use_colors = use_colors
    
    def send_notification(self, event: FlightStateChangeEvent):
        """
        send notification to console.
        
        args:
            event: flight state change event to notify about
        """
        timestamp_str = event.timestamp.strftime("%Y-%m-%d %H:%M:%S UTC")
        flight = event.flight_info
        
        # build notification message
        header = f"[{timestamp_str}] flight notification"
        separator = "=" * 60
        
        details = [
            f"flight: {flight.ident}",
            f"route: {flight.origin} -> {flight.destination}",
            f"status: {flight.status.value}",
            f"event: {event.change_type.value.upper()}",
            f"message: {event.message}"
        ]
        
        # add timing information
        if flight.scheduled_departure:
            details.append(f"scheduled departure: {self._format_time(flight.scheduled_departure)}")
        if flight.actual_departure:
            details.append(f"actual departure: {self._format_time(flight.actual_departure)}")
        if flight.scheduled_arrival:
            details.append(f"scheduled arrival: {self._format_time(flight.scheduled_arrival)}")
        if flight.estimated_arrival:
            details.append(f"estimated arrival: {self._format_time(flight.estimated_arrival)}")
        if flight.actual_arrival:
            details.append(f"actual arrival: {self._format_time(flight.actual_arrival)}")
        
        # format with colors if enabled
        if self._use_colors:
            color = self.COLORS.get(event.change_type, "")
            print(f"\n{color}{self.BOLD}{separator}{self.RESET}")
            print(f"{color}{self.BOLD}{header}{self.RESET}")
            print(f"{color}{separator}{self.RESET}")
            for detail in details:
                print(f"{color}{detail}{self.RESET}")
            print(f"{color}{separator}{self.RESET}\n")
        else:
            print(f"\n{separator}")
            print(header)
            print(separator)
            for detail in details:
                print(detail)
            print(f"{separator}\n")
        
        # also log
        logger.info(f"notification sent: {event.change_type.value} for {flight.ident}")
    
    @staticmethod
    def _format_time(dt: datetime) -> str:
        """
        format datetime for display.
        
        args:
            dt: datetime to format
            
        returns:
            formatted time string
        """
        return dt.strftime("%Y-%m-%d %H:%M UTC")


class FileNotificationHandler(NotificationHandler):
    """notification handler that writes to file."""
    
    def __init__(self, filepath: str):
        """
        initialize file notification handler.
        
        args:
            filepath: path to notification log file
        """
        self._filepath = filepath
    
    def send_notification(self, event: FlightStateChangeEvent):
        """
        write notification to file.
        
        args:
            event: flight state change event to notify about
        """
        try:
            with open(self._filepath, 'a', encoding='utf-8') as f:
                timestamp = event.timestamp.strftime("%Y-%m-%d %H:%M:%S UTC")
                f.write(f"[{timestamp}] {event.change_type.value}: {event.message}\n")
                f.write(f"  flight: {event.flight_info.ident}\n")
                f.write(f"  route: {event.flight_info.origin} -> {event.flight_info.destination}\n")
                f.write(f"  status: {event.flight_info.status.value}\n")
                f.write("\n")
            logger.info(f"notification written to file: {self._filepath}")
        except Exception as e:
            logger.error(f"failed to write notification to file: {e}")


class CompositeNotificationHandler(NotificationHandler):
    """notification handler that delegates to multiple handlers."""
    
    def __init__(self):
        """initialize composite notification handler."""
        self._handlers: list[NotificationHandler] = []
    
    def add_handler(self, handler: NotificationHandler):
        """
        add notification handler to composite.
        
        args:
            handler: notification handler to add
        """
        self._handlers.append(handler)
    
    def send_notification(self, event: FlightStateChangeEvent):
        """
        send notification to all registered handlers.
        
        args:
            event: flight state change event to notify about
        """
        for handler in self._handlers:
            try:
                handler.send_notification(event)
            except Exception as e:
                logger.error(f"error in notification handler: {e}")
