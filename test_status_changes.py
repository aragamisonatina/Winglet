"""mock test for demonstrating flight status changes."""

import logging
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any

from models import FlightInfo, FlightStatus
from api_client import FlightAwareClient


logger = logging.getLogger(__name__)


class MockFlightAwareClient(FlightAwareClient):
    """mock api client that simulates flight status changes."""
    
    def __init__(self):
        """initialize mock client without api key."""
        self._poll_count = 0
        self._base_time = datetime.now(timezone.utc)
    
    def get_flight_info(self, flight_ident: str) -> Optional[FlightInfo]:
        """
        return simulated flight data that changes between polls.
        
        args:
            flight_ident: flight identifier
            
        returns:
            simulated flight information
        """
        self._poll_count += 1
        
        # simulate different states based on poll count
        if self._poll_count == 1:
            # poll 1: scheduled flight
            return self._create_scheduled_flight(flight_ident)
        elif self._poll_count == 2:
            # poll 2: flight delayed
            return self._create_delayed_flight(flight_ident)
        elif self._poll_count == 3:
            # poll 3: flight departed
            return self._create_departed_flight(flight_ident)
        elif self._poll_count == 4:
            # poll 4: flight en route
            return self._create_enroute_flight(flight_ident)
        else:
            # poll 5+: flight landed
            return self._create_landed_flight(flight_ident)
    
    def _create_scheduled_flight(self, flight_ident: str) -> FlightInfo:
        """create scheduled flight data."""
        scheduled_dep = self._base_time + timedelta(hours=2)
        scheduled_arr = scheduled_dep + timedelta(hours=3)
        
        return FlightInfo(
            flight_id=f"TEST-{flight_ident}",
            ident=flight_ident,
            operator="test airlines",
            origin="SFO",
            destination="JFK",
            status=FlightStatus.SCHEDULED,
            scheduled_departure=scheduled_dep,
            actual_departure=None,
            estimated_departure=scheduled_dep,
            scheduled_arrival=scheduled_arr,
            actual_arrival=None,
            estimated_arrival=scheduled_arr,
            last_updated=datetime.now(timezone.utc)
        )
    
    def _create_delayed_flight(self, flight_ident: str) -> FlightInfo:
        """create delayed flight data."""
        scheduled_dep = self._base_time + timedelta(hours=2)
        estimated_dep = scheduled_dep + timedelta(minutes=30)  # 30 min delay
        scheduled_arr = scheduled_dep + timedelta(hours=3)
        estimated_arr = estimated_dep + timedelta(hours=3)
        
        return FlightInfo(
            flight_id=f"TEST-{flight_ident}",
            ident=flight_ident,
            operator="test airlines",
            origin="SFO",
            destination="JFK",
            status=FlightStatus.SCHEDULED,
            scheduled_departure=scheduled_dep,
            actual_departure=None,
            estimated_departure=estimated_dep,
            scheduled_arrival=scheduled_arr,
            actual_arrival=None,
            estimated_arrival=estimated_arr,
            last_updated=datetime.now(timezone.utc)
        )
    
    def _create_departed_flight(self, flight_ident: str) -> FlightInfo:
        """create departed flight data."""
        scheduled_dep = self._base_time + timedelta(hours=2)
        actual_dep = self._base_time - timedelta(minutes=5)  # just departed
        scheduled_arr = scheduled_dep + timedelta(hours=3)
        estimated_arr = actual_dep + timedelta(hours=3)
        
        return FlightInfo(
            flight_id=f"TEST-{flight_ident}",
            ident=flight_ident,
            operator="test airlines",
            origin="SFO",
            destination="JFK",
            status=FlightStatus.DEPARTED,
            scheduled_departure=scheduled_dep,
            actual_departure=actual_dep,
            estimated_departure=None,
            scheduled_arrival=scheduled_arr,
            actual_arrival=None,
            estimated_arrival=estimated_arr,
            last_updated=datetime.now(timezone.utc)
        )
    
    def _create_enroute_flight(self, flight_ident: str) -> FlightInfo:
        """create en route flight data."""
        scheduled_dep = self._base_time + timedelta(hours=2)
        actual_dep = self._base_time - timedelta(minutes=35)
        scheduled_arr = scheduled_dep + timedelta(hours=3)
        estimated_arr = actual_dep + timedelta(hours=3)
        
        return FlightInfo(
            flight_id=f"TEST-{flight_ident}",
            ident=flight_ident,
            operator="test airlines",
            origin="SFO",
            destination="JFK",
            status=FlightStatus.EN_ROUTE,
            scheduled_departure=scheduled_dep,
            actual_departure=actual_dep,
            estimated_departure=None,
            scheduled_arrival=scheduled_arr,
            actual_arrival=None,
            estimated_arrival=estimated_arr,
            last_updated=datetime.now(timezone.utc)
        )
    
    def _create_landed_flight(self, flight_ident: str) -> FlightInfo:
        """create landed flight data."""
        scheduled_dep = self._base_time - timedelta(hours=1)
        actual_dep = scheduled_dep - timedelta(minutes=5)
        scheduled_arr = scheduled_dep + timedelta(hours=3)
        actual_arr = actual_dep + timedelta(hours=2, minutes=50)  # 10 min early
        
        return FlightInfo(
            flight_id=f"TEST-{flight_ident}",
            ident=flight_ident,
            operator="test airlines",
            origin="SFO",
            destination="JFK",
            status=FlightStatus.LANDED,
            scheduled_departure=scheduled_dep,
            actual_departure=actual_dep,
            estimated_departure=None,
            scheduled_arrival=scheduled_arr,
            actual_arrival=actual_arr,
            estimated_arrival=None,
            last_updated=datetime.now(timezone.utc)
        )
    
    def close(self):
        """mock close method."""
        pass


def run_test():
    """run mock test demonstrating status changes."""
    import time
    from flight_tracker import FlightTracker
    from notifications import ConsoleNotificationHandler
    
    print("\n" + "="*70)
    print("mock flight status change test")
    print("="*70)
    print("\nthis will simulate flight going through:")
    print("1. scheduled")
    print("2. delayed (30 minutes)")
    print("3. takeoff")
    print("4. en route")
    print("5. landing\n")
    print("polling every 10 seconds to demonstrate changes")
    print("="*70 + "\n")
    
    # setup
    mock_client = MockFlightAwareClient()
    tracker = FlightTracker(mock_client, delay_threshold_minutes=15)
    
    # setup notification
    notifier = ConsoleNotificationHandler(use_colors=True)
    tracker.register_callback(notifier.send_notification)
    
    # add test flight
    tracker.add_flight("TEST123")
    
    # poll 5 times
    for i in range(5):
        print(f"\npoll #{i+1}")
        print("-"*70)
        tracker.update_all_flights()
        
        # display status
        flights = tracker.get_tracked_flights()
        for ident, info in flights.items():
            print(f"status: {info.status.value}")
            if info.is_delayed():
                print("WARNING: flight is delayed")
            elif info.actual_arrival:
                print("INFO: flight has landed")
        
        if i < 4:
            print("\nwaiting 10 seconds for next poll...")
            time.sleep(10)
    
    print("\n" + "="*70)
    print("test complete - you should have seen:")
    print("- delay notification")
    print("- takeoff notification")
    print("- landing notification")
    print("="*70 + "\n")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_test()
