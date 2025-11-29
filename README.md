# winglet

real-time flight tracking and notification system using flightaware api

## features

- real-time flight status monitoring
- periodic status display after each polling cycle
- notifications for key events:
  - takeoff (when flight departs)
  - landing (when flight arrives)
  - delays (when flight is delayed beyond threshold)
  - ahead of schedule (when flight arrives early)
  - cancellations
  - diversions
- multiple notification methods:
  - console (color-coded output)
  - file logging
  - windows toast notifications (native system notifications)
- configurable polling intervals
- comprehensive logging
- follows ilp best practices for software engineering

## installation

1. clone repository:
```bash
cd c:\Users\gabea\PycharmProjects\Winglet
```

2. install dependencies:
```bash
pip install -r requirements.txt
```

4. configure api credentials: notifications:
```bash
pip install win10toast
```
note: windows toast notifications work without special permissions on windows 10/11

3. configure api credentials:
   - copy `.env.example` to `.env`
   - add your flightaware api key to `.env`:
```
FLIGHTAWARE_API_KEY=your_actual_api_key_here
```

## getting flightaware api key

1. visit https://www.flightaware.com/commercial/aeroapi/
2. sign up for account
3. subscribe to aeroapi plan
4. obtain api key from dashboard

## usage

### basic usage

track single flight:
```bash
python main.py UAL123
```

track multiple flights:
```bash
python main.py UAL123 DAL456 SWA789
```

### command line options

```bash
python main.py [flights] [options]

arguments:
  flights              flight identifiers to track (e.g., UAL123, DAL456)

options:
  --interval SECONDS   polling interval in seconds (default: 60)
  --notification TYPE  notification method: console, file, or both (default: console)
  --list              list currently tracked flights and exit
  --log-level LEVEL   logging level: DEBUG, INFO, WARNING, ERROR (default: INFO)
  -h, --help          show help message
```

### examples

track flights with 30-second polling:
```bash
python main.py --interval 30 UAL123 DAL456
```

save notifications to file:
```bash
python main.py --notification file UAL123
```

enable both console and file notifications:
```bash
python main.py --notification both UAL123
```

verbose logging:
```bash
python main.py --log-level DEBUG UAL123
```

## configuration

environment variables can be set in `.env` file:

- `FLIGHTAWARE_API_KEY` (required): flightaware api key
- `POLLING_INTERVAL` (optional): default polling interval in seconds
- `NOTIFICATION_METHOD` (optional): default notification method (console/file/both)

## architecture

### components

- **config.py**: configuration management using environment variables
- **models.py**: data models for flights and state changes
- **api_client.py**: flightaware api client with error handling
- **flight_tracker.py**: flight monitoring and state change detection
- **notifications.py**: notification handlers (console, file, composite)
- **main.py**: application entry point and cli interface

### design principles

- **single responsibility**: each class has focused purpose
- **dependency injection**: components receive dependencies via constructor
- **abstraction**: notification handlers use abstract base class
- **error handling**: comprehensive error handling throughout
- **logging**: detailed logging for debugging and monitoring
- **type hints**: full type annotations for better code quality
- **documentation**: docstrings follow consistent format

### state change detection

winglet monitors following state transitions:

- **takeoff**: `actual_departure` changes from none to timestamp
- **landing**: `actual_arrival` changes from none to timestamp
- **delay**: flight becomes delayed beyond configured threshold
- **ahead of schedule**: flight becomes early beyond configured threshold
- **cancellation**: flight status changes to cancelled
- **diversion**: flight status changes to diverted

## notification output

notifications include:

- timestamp
- flight identifier
- route (origin → destination)
- current status
- event type
- descriptive message
- scheduled times
- actual/estimated times

## logging

application logs to:
- console (stdout)
- `winglet.log` file
- `notifications.log` (when file notifications enabled)

## error handling

- api errors logged and tracked without crashing application
- network failures handled gracefully
- invalid flight identifiers reported to user
- missing configuration caught at startup

## limitations

- requires active flightaware aeroapi subscription
- polling-based (not real-time websocket)
- rate limits depend on api plan
- historical flight data not stored

## troubleshooting

### "FLIGHTAWARE_API_KEY environment variable is required"
ensure `.env` file exists with valid api key

### "could not find flight XXX"
verify flight identifier is correct and flight exists in flightaware database

### api errors
check api key validity and subscription status

## contributing

follow these coding standards:
- use lowercase for documentation without articles (a/an/the)
- follow pep 8 style guide
- add type hints to all functions
- write docstrings for all public methods
- keep functions small and focused
- use meaningful variable names
- handle errors appropriately

## license

this project is provided as-is for educational and personal use
