"""main entry point for winglet flight tracking application."""

import argparse
import logging
import sys
import time
from typing import Optional

from config import Config
from api_client import FlightAwareClient, FlightAwareAPIError
from flight_tracker import FlightTracker
from notifications import (
    ConsoleNotificationHandler,
    FileNotificationHandler,
    CompositeNotificationHandler
)
from windows_notifications import WindowsNotifier
from datetime import datetime, timezone, timezone


# configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('winglet.log')
    ]
)

logger = logging.getLogger(__name__)


class WingletApp:
    """main application class for winglet flight tracker."""
    
    def __init__(self, config: Config):
        """
        initialize winglet application.
        
        args:
            config: application configuration
        """
        self._config = config
        self._api_client: Optional[FlightAwareClient] = None
        self._tracker: Optional[FlightTracker] = None
        self._running = False
    
    def setup(self):
        """initialize application components."""
        logger.info("initializing winglet application")
        
        # create api client
        self._api_client = FlightAwareClient(self._config.api_key)
        
        # create flight tracker
        self._tracker = FlightTracker(self._api_client)
        
        # setup notification handlers
        notification_handler = CompositeNotificationHandler()
        
        if self._config.notification_method in ["console", "both"]:
            notification_handler.add_handler(ConsoleNotificationHandler(use_colors=True))
        
        if self._config.notification_method in ["file", "both"]:
            notification_handler.add_handler(FileNotificationHandler("notifications.log"))
        
        # setup windows notifications
        self._windows_notifier = WindowsNotifier()
        if self._windows_notifier.is_available():
            notification_handler.add_handler(self._windows_notifier)
            logger.info("windows toast notifications enabled")
        else:
            logger.info("windows toast notifications not available")
        
        # register notification callback
        self._tracker.register_callback(notification_handler.send_notification)
        
        logger.info("winglet application initialized successfully")
    
    def add_flight(self, flight_ident: str) -> bool:
        """
        add flight to tracking.
        
        args:
            flight_ident: flight identifier (e.g., "UAL123")
            
        returns:
            true if flight was added successfully
        """
        if not self._tracker:
            logger.error("tracker not initialized")
            return False
        
        return self._tracker.add_flight(flight_ident)
    
    def run(self):
        """run main tracking loop."""
        if not self._tracker:
            logger.error("tracker not initialized, call setup() first")
            return
        
        self._running = True
        logger.info(f"starting flight tracking (polling every {self._config.polling_interval}s)")
        
        try:
            poll_count = 0
            while self._running:
                poll_count += 1
                current_time = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
                
                print(f"\n{'='*70}")
                print(f"poll #{poll_count} - {current_time}")
                print(f"{'='*70}")
                
                try:
                    self._tracker.update_all_flights()
                    
                    # display current status of all tracked flights
                    self._display_flight_status()
                    
                except FlightAwareAPIError as e:
                    logger.error(f"api error during update: {e}")
                    print(f"WARNING: api error: {e}")
                except Exception as e:
                    logger.error(f"unexpected error during update: {e}")
                    print(f"WARNING: error: {e}")
                
                print(f"\nnext check in {self._config.polling_interval} seconds...")
                time.sleep(self._config.polling_interval)
                
        except KeyboardInterrupt:
            logger.info("received interrupt signal, shutting down")
            print("\n\nshutting down...")
        finally:
            self.shutdown()
    
    def shutdown(self):
        """cleanup and shutdown application."""
        logger.info("shutting down winglet application")
        self._running = False
        
        if self._api_client:
            self._api_client.close()
        
        logger.info("winglet application shutdown complete")
    
    def _display_flight_status(self):
        """display current status of all tracked flights."""
        if not self._tracker:
            return
        
        flights = self._tracker.get_tracked_flights()
        
        if not flights:
            print("\nno flights currently being tracked")
            return
        
        now = datetime.now(timezone.utc)
        
        for ident, info in flights.items():
            print(f"\nflight: {ident}")
            print(f"   operator: {info.operator or 'unknown'}")
            print(f"   route: {info.origin} -> {info.destination}")
            print(f"   status: {info.status.value.upper()}")
            
            if info.scheduled_departure:
                print(f"   scheduled departure: {info.scheduled_departure.strftime('%Y-%m-%d %H:%M UTC')}")
                if not info.actual_departure and info.scheduled_departure > now:
                    minutes_to_departure = int((info.scheduled_departure - now).total_seconds() / 60)
                    hours = minutes_to_departure // 60
                    mins = minutes_to_departure % 60
                    if hours > 0:
                        print(f"   time to departure: {hours}h {mins}m")
                    else:
                        print(f"   time to departure: {mins} minutes")
            
            if info.actual_departure:
                print(f"   actual departure: {info.actual_departure.strftime('%Y-%m-%d %H:%M UTC')}")
            elif info.estimated_departure:
                print(f"   estimated departure: {info.estimated_departure.strftime('%Y-%m-%d %H:%M UTC')}")
            
            if info.scheduled_arrival:
                print(f"   scheduled arrival: {info.scheduled_arrival.strftime('%Y-%m-%d %H:%M UTC')}")
                if not info.actual_arrival and info.scheduled_arrival > now:
                    minutes_to_arrival = int((info.scheduled_arrival - now).total_seconds() / 60)
                    hours = minutes_to_arrival // 60
                    mins = minutes_to_arrival % 60
                    if hours > 0:
                        print(f"   time to arrival: {hours}h {mins}m")
                    else:
                        print(f"   time to arrival: {mins} minutes")
            
            if info.actual_arrival:
                print(f"   actual arrival: {info.actual_arrival.strftime('%Y-%m-%d %H:%M UTC')}")
            elif info.estimated_arrival:
                print(f"   estimated arrival: {info.estimated_arrival.strftime('%Y-%m-%d %H:%M UTC')}")
            
            # show delay/early status
            if info.is_delayed():
                print(f"   WARNING: delayed")
            elif info.is_ahead_of_schedule():
                print(f"   INFO: ahead of schedule")
            else:
                print(f"   INFO: on time")
    
    def list_tracked_flights(self):
        """display currently tracked flights."""
        if not self._tracker:
            logger.error("tracker not initialized")
            return
        
        flights = self._tracker.get_tracked_flights()
        
        if not flights:
            print("\nno flights currently being tracked\n")
            return
        
        print("\n" + "=" * 70)
        print("currently tracked flights")
        print("=" * 70)
        
        for ident, info in flights.items():
            print(f"\nflight: {ident}")
            print(f"   route: {info.origin} -> {info.destination}")
            print(f"  status: {info.status.value}")
            if info.scheduled_departure:
                print(f"  scheduled departure: {info.scheduled_departure.strftime('%Y-%m-%d %H:%M UTC')}")
            if info.scheduled_arrival:
                print(f"  scheduled arrival: {info.scheduled_arrival.strftime('%Y-%m-%d %H:%M UTC')}")
        
        print("=" * 70 + "\n")


def parse_arguments():
    """
    parse command line arguments.
    
    returns:
        parsed arguments
    """
    parser = argparse.ArgumentParser(
        description="winglet - real-time flight tracking and notification system",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  winglet UAL123 DAL456         track multiple flights
  winglet --list                list tracked flights and exit
  winglet --interval 30 UAL123  check flight every 30 seconds
        """
    )
    
    parser.add_argument(
        'flights',
        nargs='*',
        help='flight identifiers to track (e.g., UAL123, DAL456)'
    )
    
    parser.add_argument(
        '--interval',
        type=int,
        default=60,
        help='polling interval in seconds (default: 60)'
    )
    
    parser.add_argument(
        '--notification',
        choices=['console', 'file', 'both'],
        default='console',
        help='notification method (default: console)'
    )
    
    parser.add_argument(
        '--list',
        action='store_true',
        help='list currently tracked flights and exit'
    )
    
    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='logging level (default: INFO)'
    )
    
    return parser.parse_args()


def prompt_for_flights():
    """
    prompt user for flight numbers to track.
    
    returns:
        list of flight identifiers
    """
    print("\n" + "=" * 70)
    print("winglet - flight tracking system")
    print("=" * 70)
    print("\nenter flight numbers to track")
    print("format: three-letter airline code + flight number")
    print("examples: UAL123 (united airlines 123)")
    print("          DAL456 (delta airlines 456)")
    print("          JAL66 (japan airlines 66)")
    print("          SWA789 (southwest airlines 789)")
    print("\npress enter without input when done adding flights")
    print("=" * 70 + "\n")
    
    flights = []
    while True:
        try:
            flight = input(f"enter flight {len(flights) + 1} (or press enter to finish): ").strip().upper()
            
            if not flight:
                if flights:
                    break
                else:
                    print("  WARNING: please enter at least one flight")
                    continue
            
            # basic validation
            if len(flight) < 4:
                print(f"  ERROR: '{flight}' is too short - should be 3 letters + number (e.g., JAL66)")
                continue
            
            if not flight[:3].isalpha():
                print(f"  ERROR: '{flight}' should start with 3 letters (airline code)")
                continue
            
            if not any(c.isdigit() for c in flight[3:]):
                print(f"  ERROR: '{flight}' should have flight number after airline code")
                continue
            
            flights.append(flight)
            print(f"  OK: added {flight}")
            
        except (KeyboardInterrupt, EOFError):
            print("\n\ninterrupted by user")
            if flights:
                print(f"will track {len(flights)} flight(s)")
                break
            else:
                sys.exit(0)
    
    return flights


def main():
    """main entry point for application."""
    args = parse_arguments()
    
    # set log level
    logging.getLogger().setLevel(getattr(logging, args.log_level))
    
    try:
        # load configuration
        config = Config.from_env()
        config.polling_interval = args.interval
        config.notification_method = args.notification
        
    except ValueError as e:
        logger.error(f"configuration error: {e}")
        logger.error("please ensure FLIGHTAWARE_API_KEY is set in .env file")
        sys.exit(1)
    
    # create and setup application
    app = WingletApp(config)
    
    try:
        app.setup()
    except Exception as e:
        logger.error(f"failed to initialize application: {e}")
        sys.exit(1)
    
    # handle list command
    if args.list:
        app.list_tracked_flights()
        return
    
    # get flights from command line or prompt user
    if args.flights:
        flights_to_track = args.flights
    else:
        flights_to_track = prompt_for_flights()
    
    if not flights_to_track:
        logger.error("no flights specified")
        sys.exit(1)
    
    # add flights to tracker
    print(f"\nadding {len(flights_to_track)} flight(s) to tracker...\n")
    for flight_ident in flights_to_track:
        if not app.add_flight(flight_ident):
            logger.warning(f"could not add flight {flight_ident}")
    
    # start tracking
    print("starting flight monitoring...")
    print(f"checking status every {config.polling_interval} seconds")
    print("press ctrl+c to stop\n")
    app.run()


if __name__ == "__main__":
    main()
