"""example usage of winglet flight tracking."""

import logging
import time
from datetime import datetime

from config import Config
from api_client import FlightAwareClient
from flight_tracker import FlightTracker
from notifications import ConsoleNotificationHandler
from models import FlightStateChangeEvent


def example_basic_tracking():
    """demonstrate basic flight tracking."""
    print("\n=== example: basic flight tracking ===\n")
    
    # load configuration
    config = Config.from_env()
    
    # create api client
    with FlightAwareClient(config.api_key) as client:
        # create flight tracker
        tracker = FlightTracker(client)
        
        # setup console notifications
        notifier = ConsoleNotificationHandler(use_colors=True)
        tracker.register_callback(notifier.send_notification)
        
        # add flight to track
        flight_ident = "UAL123"  # replace with real flight
        print(f"adding flight {flight_ident} to tracker...")
        
        if tracker.add_flight(flight_ident):
            print(f"successfully tracking {flight_ident}")
            
            # monitor for 5 minutes
            for i in range(5):
                print(f"\nupdate {i+1}/5 - checking flight status...")
                tracker.update_all_flights()
                time.sleep(60)  # wait 1 minute
                
        else:
            print(f"failed to add flight {flight_ident}")


def example_multiple_flights():
    """demonstrate tracking multiple flights."""
    print("\n=== example: tracking multiple flights ===\n")
    
    config = Config.from_env()
    
    with FlightAwareClient(config.api_key) as client:
        tracker = FlightTracker(client)
        
        # setup notifications
        notifier = ConsoleNotificationHandler(use_colors=True)
        tracker.register_callback(notifier.send_notification)
        
        # add multiple flights
        flights = ["UAL123", "DAL456", "SWA789"]  # replace with real flights
        
        for flight_ident in flights:
            if tracker.add_flight(flight_ident):
                print(f"✓ tracking {flight_ident}")
            else:
                print(f"✗ could not track {flight_ident}")
        
        # list tracked flights
        tracked = tracker.get_tracked_flights()
        print(f"\ncurrently tracking {len(tracked)} flight(s)")


def example_custom_notification():
    """demonstrate custom notification handler."""
    print("\n=== example: custom notification handler ===\n")
    
    def custom_handler(event: FlightStateChangeEvent):
        """custom notification handler example."""
        print(f"\n🔔 custom notification!")
        print(f"   flight: {event.flight_info.ident}")
        print(f"   event: {event.change_type.value}")
        print(f"   time: {event.timestamp.strftime('%H:%M:%S')}")
        print(f"   {event.message}\n")
    
    config = Config.from_env()
    
    with FlightAwareClient(config.api_key) as client:
        tracker = FlightTracker(client)
        
        # register custom callback
        tracker.register_callback(custom_handler)
        
        # add flight
        flight_ident = "UAL123"
        if tracker.add_flight(flight_ident):
            print(f"tracking {flight_ident} with custom notifications")
            tracker.update_all_flights()


def example_flight_info_query():
    """demonstrate querying flight information."""
    print("\n=== example: query flight information ===\n")
    
    config = Config.from_env()
    
    with FlightAwareClient(config.api_key) as client:
        flight_ident = "UAL123"  # replace with real flight
        print(f"fetching information for {flight_ident}...\n")
        
        flight_info = client.get_flight_info(flight_ident)
        
        if flight_info:
            print(f"flight: {flight_info.ident}")
            print(f"operator: {flight_info.operator}")
            print(f"route: {flight_info.origin} → {flight_info.destination}")
            print(f"status: {flight_info.status.value}")
            
            if flight_info.scheduled_departure:
                print(f"scheduled departure: {flight_info.scheduled_departure}")
            if flight_info.actual_departure:
                print(f"actual departure: {flight_info.actual_departure}")
            if flight_info.scheduled_arrival:
                print(f"scheduled arrival: {flight_info.scheduled_arrival}")
            if flight_info.estimated_arrival:
                print(f"estimated arrival: {flight_info.estimated_arrival}")
            
            # check delay status
            if flight_info.is_delayed():
                print("\n⚠️  flight is delayed")
            elif flight_info.is_ahead_of_schedule():
                print("\n✓ flight is ahead of schedule")
            else:
                print("\n✓ flight is on time")
        else:
            print(f"flight {flight_ident} not found")


def main():
    """run examples."""
    # configure logging
    logging.basicConfig(level=logging.WARNING)
    
    print("\n" + "="*60)
    print("winglet flight tracking - usage examples")
    print("="*60)
    
    try:
        # uncomment example you want to run:
        
        # example_flight_info_query()
        # example_custom_notification()
        # example_multiple_flights()
        # example_basic_tracking()
        
        print("\nuncomment example in examples.py to run")
        print("make sure to replace flight identifiers with real flights\n")
        
    except ValueError as e:
        print(f"\nerror: {e}")
        print("please ensure FLIGHTAWARE_API_KEY is set in .env file\n")
    except Exception as e:
        print(f"\nunexpected error: {e}\n")


if __name__ == "__main__":
    main()
