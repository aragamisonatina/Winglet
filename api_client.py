"""flightaware api client for retrieving flight information."""

import logging
from datetime import datetime
from typing import Optional, Dict, Any

import requests

from models import FlightInfo, FlightStatus


logger = logging.getLogger(__name__)


class FlightAwareAPIError(Exception):
    """custom exception for flightaware api errors."""
    pass


class FlightAwareClient:
    """client for interacting with flightaware aeroapi."""
    
    BASE_URL = "https://aeroapi.flightaware.com/aeroapi"
    
    def __init__(self, api_key: str):
        """
        initialize flightaware client.
        
        args:
            api_key: flightaware api key for authentication
        """
        self._api_key = api_key
        self._session = requests.Session()
        self._session.headers.update({
            "x-apikey": self._api_key,
            "Accept": "application/json"
        })
    
    def get_flight_info(self, flight_ident: str) -> Optional[FlightInfo]:
        """
        retrieve current flight information.
        
        args:
            flight_ident: flight identifier (e.g., "UAL123")
            
        returns:
            flight information or none if not found
            
        raises:
            FlightAwareAPIError: if api request fails
        """
        try:
            url = f"{self.BASE_URL}/flights/{flight_ident}"
            response = self._session.get(url, timeout=10)
            
            if response.status_code == 404:
                logger.warning(f"flight {flight_ident} not found")
                return None
            
            response.raise_for_status()
            data = response.json()
            
            if not data.get("flights"):
                logger.warning(f"no flights found for {flight_ident}")
                return None
            
            # get most recent flight
            flight_data = data["flights"][0]
            return self._parse_flight_data(flight_data)
            
        except requests.RequestException as e:
            logger.error(f"api request failed: {e}")
            raise FlightAwareAPIError(f"failed to fetch flight info: {e}") from e
    
    def _parse_flight_data(self, data: Dict[str, Any]) -> FlightInfo:
        """
        parse raw api response into flightinfo object.
        
        args:
            data: raw flight data from api
            
        returns:
            parsed flight information
        """
        # parse timestamps
        scheduled_out = self._parse_timestamp(data.get("scheduled_out"))
        actual_out = self._parse_timestamp(data.get("actual_out"))
        estimated_out = self._parse_timestamp(data.get("estimated_out"))
        scheduled_in = self._parse_timestamp(data.get("scheduled_in"))
        actual_in = self._parse_timestamp(data.get("actual_in"))
        estimated_in = self._parse_timestamp(data.get("estimated_in"))
        
        # determine flight status
        status = self._determine_status(data, actual_out, actual_in)
        
        return FlightInfo(
            flight_id=data.get("fa_flight_id", ""),
            ident=data.get("ident", ""),
            operator=data.get("operator", ""),
            origin=data.get("origin", {}).get("code", ""),
            destination=data.get("destination", {}).get("code", ""),
            status=status,
            scheduled_departure=scheduled_out,
            actual_departure=actual_out,
            estimated_departure=estimated_out,
            scheduled_arrival=scheduled_in,
            actual_arrival=actual_in,
            estimated_arrival=estimated_in,
            last_updated=datetime.utcnow()
        )
    
    @staticmethod
    def _parse_timestamp(timestamp_str: Optional[str]) -> Optional[datetime]:
        """
        parse iso timestamp string to datetime.
        
        args:
            timestamp_str: iso format timestamp string
            
        returns:
            datetime object or none
        """
        if not timestamp_str:
            return None
        try:
            # handle iso format with Z suffix
            if timestamp_str.endswith('Z'):
                timestamp_str = timestamp_str[:-1] + '+00:00'
            return datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        except (ValueError, AttributeError) as e:
            logger.warning(f"failed to parse timestamp {timestamp_str}: {e}")
            return None
    
    @staticmethod
    def _determine_status(
        data: Dict[str, Any],
        actual_out: Optional[datetime],
        actual_in: Optional[datetime]
    ) -> FlightStatus:
        """
        determine flight status from api data.
        
        args:
            data: raw flight data
            actual_out: actual departure time
            actual_in: actual arrival time
            
        returns:
            flight status enum value
        """
        status_str = data.get("status", "").lower()
        
        if "cancel" in status_str:
            return FlightStatus.CANCELLED
        if "divert" in status_str:
            return FlightStatus.DIVERTED
        if actual_in:
            return FlightStatus.LANDED
        if actual_out:
            return FlightStatus.EN_ROUTE
        if data.get("estimated_out") or data.get("scheduled_out"):
            return FlightStatus.SCHEDULED
        
        return FlightStatus.SCHEDULED
    
    def close(self):
        """close http session."""
        self._session.close()
    
    def __enter__(self):
        """context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """context manager exit."""
        self.close()
