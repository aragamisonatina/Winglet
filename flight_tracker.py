"""flight tracking service for monitoring flight status changes."""

import logging
from typing import Optional, Dict, Callable
from datetime import datetime

from models import FlightInfo, FlightStatus, StateChange, FlightStateChangeEvent
from api_client import FlightAwareClient


logger = logging.getLogger(__name__)


class FlightTracker:
    """tracks flight status and detects state changes."""
    
    def __init__(self, api_client: FlightAwareClient, delay_threshold_minutes: int = 15):
        """
        initialize flight tracker.
        
        args:
            api_client: flightaware api client instance
            delay_threshold_minutes: minutes threshold for delay/early notifications
        """
        self._api_client = api_client
        self._delay_threshold = delay_threshold_minutes
        self._tracked_flights: Dict[str, FlightInfo] = {}
        self._event_callbacks: list[Callable[[FlightStateChangeEvent], None]] = []
    
    def register_callback(self, callback: Callable[[FlightStateChangeEvent], None]):
        """
        register callback function for state change events.
        
        args:
            callback: function to call when state change occurs
        """
        self._event_callbacks.append(callback)
    
    def add_flight(self, flight_ident: str) -> bool:
        """
        add flight to tracking list.
        
        args:
            flight_ident: flight identifier to track
            
        returns:
            true if flight was added successfully
        """
        try:
            flight_info = self._api_client.get_flight_info(flight_ident)
            if flight_info:
                self._tracked_flights[flight_ident] = flight_info
                logger.info(f"now tracking flight {flight_ident}")
                return True
            else:
                logger.warning(f"could not find flight {flight_ident}")
                return False
        except Exception as e:
            logger.error(f"error adding flight {flight_ident}: {e}")
            return False
    
    def remove_flight(self, flight_ident: str):
        """
        remove flight from tracking list.
        
        args:
            flight_ident: flight identifier to stop tracking
        """
        if flight_ident in self._tracked_flights:
            del self._tracked_flights[flight_ident]
            logger.info(f"stopped tracking flight {flight_ident}")
    
    def update_all_flights(self):
        """update status for all tracked flights and detect changes."""
        for flight_ident in list(self._tracked_flights.keys()):
            try:
                self._update_flight(flight_ident)
            except Exception as e:
                logger.error(f"error updating flight {flight_ident}: {e}")
    
    def _update_flight(self, flight_ident: str):
        """
        update single flight and detect state changes.
        
        args:
            flight_ident: flight identifier to update
        """
        new_info = self._api_client.get_flight_info(flight_ident)
        if not new_info:
            logger.warning(f"could not fetch updated info for {flight_ident}")
            return
        
        old_info = self._tracked_flights.get(flight_ident)
        if old_info:
            state_changes = self._detect_state_changes(old_info, new_info)
            for change in state_changes:
                self._notify_event(change)
        
        self._tracked_flights[flight_ident] = new_info
    
    def _detect_state_changes(
        self,
        old_info: FlightInfo,
        new_info: FlightInfo
    ) -> list[FlightStateChangeEvent]:
        """
        detect state changes between old and new flight info.
        
        args:
            old_info: previous flight information
            new_info: current flight information
            
        returns:
            list of detected state change events
        """
        events = []
        timestamp = datetime.utcnow()
        
        # check for takeoff
        if not old_info.actual_departure and new_info.actual_departure:
            events.append(FlightStateChangeEvent(
                flight_info=new_info,
                change_type=StateChange.TAKEOFF,
                timestamp=timestamp,
                message=f"flight {new_info.ident} has departed from {new_info.origin}"
            ))
        
        # check for landing
        if not old_info.actual_arrival and new_info.actual_arrival:
            events.append(FlightStateChangeEvent(
                flight_info=new_info,
                change_type=StateChange.LANDING,
                timestamp=timestamp,
                message=f"flight {new_info.ident} has landed at {new_info.destination}"
            ))
        
        # check for cancellation
        if old_info.status != FlightStatus.CANCELLED and new_info.status == FlightStatus.CANCELLED:
            events.append(FlightStateChangeEvent(
                flight_info=new_info,
                change_type=StateChange.CANCELLED,
                timestamp=timestamp,
                message=f"flight {new_info.ident} has been cancelled"
            ))
        
        # check for diversion
        if old_info.status != FlightStatus.DIVERTED and new_info.status == FlightStatus.DIVERTED:
            events.append(FlightStateChangeEvent(
                flight_info=new_info,
                change_type=StateChange.DIVERTED,
                timestamp=timestamp,
                message=f"flight {new_info.ident} has been diverted"
            ))
        
        # check for delays
        if not old_info.is_delayed(self._delay_threshold) and new_info.is_delayed(self._delay_threshold):
            delay_minutes = self._calculate_delay(new_info)
            events.append(FlightStateChangeEvent(
                flight_info=new_info,
                change_type=StateChange.DELAY,
                timestamp=timestamp,
                message=f"flight {new_info.ident} is delayed by {delay_minutes} minutes"
            ))
        
        # check for ahead of schedule
        if not old_info.is_ahead_of_schedule(self._delay_threshold) and \
           new_info.is_ahead_of_schedule(self._delay_threshold):
            early_minutes = self._calculate_early(new_info)
            events.append(FlightStateChangeEvent(
                flight_info=new_info,
                change_type=StateChange.AHEAD_OF_SCHEDULE,
                timestamp=timestamp,
                message=f"flight {new_info.ident} is ahead of schedule by {early_minutes} minutes"
            ))
        
        return events
    
    @staticmethod
    def _calculate_delay(flight_info: FlightInfo) -> int:
        """
        calculate delay in minutes.
        
        args:
            flight_info: flight information
            
        returns:
            delay in minutes
        """
        if flight_info.estimated_departure and flight_info.scheduled_departure:
            return int((flight_info.estimated_departure - flight_info.scheduled_departure).total_seconds() / 60)
        if flight_info.estimated_arrival and flight_info.scheduled_arrival:
            return int((flight_info.estimated_arrival - flight_info.scheduled_arrival).total_seconds() / 60)
        return 0
    
    @staticmethod
    def _calculate_early(flight_info: FlightInfo) -> int:
        """
        calculate how many minutes ahead of schedule.
        
        args:
            flight_info: flight information
            
        returns:
            minutes ahead of schedule
        """
        if flight_info.estimated_arrival and flight_info.scheduled_arrival:
            return int((flight_info.scheduled_arrival - flight_info.estimated_arrival).total_seconds() / 60)
        return 0
    
    def _notify_event(self, event: FlightStateChangeEvent):
        """
        notify all registered callbacks of state change event.
        
        args:
            event: state change event to notify
        """
        logger.info(f"state change detected: {event.change_type.value} for {event.flight_info.ident}")
        for callback in self._event_callbacks:
            try:
                callback(event)
            except Exception as e:
                logger.error(f"error in event callback: {e}")
    
    def get_tracked_flights(self) -> Dict[str, FlightInfo]:
        """
        get all currently tracked flights.
        
        returns:
            dictionary of flight identifiers to flight info
        """
        return self._tracked_flights.copy()
