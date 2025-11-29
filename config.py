"""configuration management for winglet application."""

import os
from dataclasses import dataclass
from typing import Optional
from pathlib import Path


def load_env_file():
    """manually load .env file if it exists."""
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip().strip('"').strip("'")
                    if key and value:
                        os.environ[key] = value


# load .env file on import
load_env_file()


@dataclass
class Config:
    """application configuration."""
    
    api_key: str
    polling_interval: int = 60  # seconds between status checks
    notification_method: str = "console"  # console, email, etc.
    
    @classmethod
    def from_env(cls) -> "Config":
        """create config from environment variables."""
        api_key = os.getenv("FLIGHTAWARE_API_KEY")
        if not api_key:
            raise ValueError("FLIGHTAWARE_API_KEY environment variable is required")
        
        return cls(
            api_key=api_key,
            polling_interval=int(os.getenv("POLLING_INTERVAL", "60")),
            notification_method=os.getenv("NOTIFICATION_METHOD", "console")
        )
