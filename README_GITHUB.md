# Winglet ✈️

Real-time flight tracking and notification system using FlightAware API.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## Features

- 🛫 Real-time flight status monitoring
- 📊 Periodic status display after each polling cycle
- 🔔 Multiple notification methods:
  - Color-coded console output
  - File logging
  - Windows toast notifications (native system notifications)
- ⏰ Configurable polling intervals
- 🎯 Tracks takeoffs, landings, delays, cancellations, and diversions
- 📝 Comprehensive logging
- 🏗️ Follows ILP best practices for software engineering

## Quick Start

### Installation

1. Clone the repository:
```bash
git clone https://github.com/YOUR_USERNAME/Winglet.git
cd Winglet
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional) Install Windows notifications:
```bash
pip install win10toast
```

### Configuration

1. Copy the example environment file:
```bash
copy .env.example .env
```

2. Edit `.env` and add your FlightAware API key:
```
FLIGHTAWARE_API_KEY=your_actual_api_key_here
```

Get your API key from [FlightAware AeroAPI](https://www.flightaware.com/commercial/aeroapi/)

### Usage

Run the application:
```bash
python main.py
```

Enter flight numbers when prompted (format: `UAL123`, `JAL66`, etc.)

Or specify flights directly:
```bash
python main.py UAL123 DAL456
```

## Examples

Track a single flight:
```bash
python main.py JAL66
```

Track multiple flights with custom polling:
```bash
python main.py --interval 30 UAL123 DAL456 SWA789
```

Save notifications to file:
```bash
python main.py --notification both UAL123
```

## Architecture

Winglet follows software engineering best practices from the ILP (Informatics Large Practical) course:

- **Separation of Concerns**: Each module has a single responsibility
- **Design Patterns**: Strategy, Observer, Composite patterns
- **SOLID Principles**: Dependency injection, open/closed principle
- **Error Handling**: Graceful degradation and comprehensive logging
- **Type Safety**: Full type hints throughout

See [ILP_DESIGN.md](ILP_DESIGN.md) for detailed architecture documentation.

## Project Structure

```
Winglet/
├── main.py                      # Application entry point
├── api_client.py                # FlightAware API client
├── flight_tracker.py            # Flight monitoring service
├── notifications.py             # Notification handlers
├── windows_notifications.py     # Windows toast notifications
├── config.py                    # Configuration management
├── models.py                    # Data models
├── requirements.txt             # Dependencies
└── docs/
    ├── README.md               # This file
    ├── QUICKSTART.md           # Quick start guide
    ├── ILP_DESIGN.md           # Architecture details
    └── PROJECT_STRUCTURE.md    # Code organization
```

## Requirements

- Python 3.8+
- `requests` library
- (Optional) `win10toast` for Windows notifications

## License

MIT License - see LICENSE file for details

## Contributing

This is an educational project for the ILP course. Contributions welcome!

## Acknowledgments

Built as part of the Informatics Large Practical course at the University of Edinburgh.
