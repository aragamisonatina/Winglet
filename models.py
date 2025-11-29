"""data models for flight tracking."""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


class FlightStatus(Enum):
    """possible flight statuses."""
    SCHEDULED = "scheduled"
    DEPARTED = "departed"
    EN_ROUTE = "en_route"
    LANDED = "landed"
    CANCELLED = "cancelled"
    DIVERTED = "diverted"
    DELAYED = "delayed"


class StateChange(Enum):
    """types of state changes to notify about."""
    TAKEOFF = "takeoff"
    LANDING = "landing"
    DELAY = "delay"
    AHEAD_OF_SCHEDULE = "ahead_of_schedule"
    CANCELLED = "cancelled"
    DIVERTED = "diverted"


@dataclass
class FlightInfo:
    """flight information container."""
    
    flight_id: str
    ident: str  # flight number (e.g., "UAL123")
    operator: Optional[str]
    origin: str
    destination: str
    status: FlightStatus
    scheduled_departure: Optional[datetime]
    actual_departure: Optional[datetime]
    estimated_departure: Optional[datetime]
    scheduled_arrival: Optional[datetime]
    actual_arrival: Optional[datetime]
    estimated_arrival: Optional[datetime]
    last_updated: datetime
    
    def is_delayed(self, threshold_minutes: int = 15) -> bool:
        """check if flight is delayed beyond threshold."""
        if self.estimated_departure and self.scheduled_departure:
            delay = (self.estimated_departure - self.scheduled_departure).total_seconds() / 60
            return delay > threshold_minutes
        if self.estimated_arrival and self.scheduled_arrival:
            delay = (self.estimated_arrival - self.scheduled_arrival).total_seconds() / 60
            return delay > threshold_minutes
        return False
    
    def is_ahead_of_schedule(self, threshold_minutes: int = 15) -> bool:
        """check if flight is ahead of schedule beyond threshold."""
        if self.estimated_arrival and self.scheduled_arrival:
            diff = (self.scheduled_arrival - self.estimated_arrival).total_seconds() / 60
            return diff > threshold_minutes
        return False


@dataclass
class FlightStateChangeEvent:
    """represents state change event for notification."""
    
    flight_info: FlightInfo
    change_type: StateChange
    timestamp: datetime
    message: str
