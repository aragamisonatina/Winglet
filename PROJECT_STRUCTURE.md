# winglet project structure

```
Winglet/
│
├── main.py                 # application entry point and cli
├── config.py               # configuration management
├── models.py               # data models (FlightInfo, StateChange, etc.)
├── api_client.py           # flightaware api client
├── flight_tracker.py       # flight monitoring and state detection
├── notifications.py        # notification handlers
├── examples.py             # usage examples
│
├── requirements.txt        # python dependencies
├── .env                   # environment variables (api key)
├── .env.example           # example environment file
├── .gitignore             # git ignore patterns
│
├── README.md              # full documentation
├── QUICKSTART.md          # quick start guide
├── PROJECT_STRUCTURE.md   # this file
│
├── __init__.py            # package initialization
│
└── (generated at runtime)
    ├── winglet.log        # application logs
    └── notifications.log  # notification history (if file mode enabled)
```

## module descriptions

### main.py
- command line interface
- application orchestration
- argument parsing
- main tracking loop

### config.py
- environment variable loading
- configuration validation
- default values

### models.py
- `FlightStatus` enum (scheduled, departed, landed, etc.)
- `StateChange` enum (takeoff, landing, delay, etc.)
- `FlightInfo` dataclass (flight details)
- `FlightStateChangeEvent` dataclass (notification event)

### api_client.py
- `FlightAwareClient` class
- http session management
- api request handling
- response parsing
- error handling

### flight_tracker.py
- `FlightTracker` class
- flight collection management
- polling and updates
- state change detection
- event callback system

### notifications.py
- `NotificationHandler` abstract base class
- `ConsoleNotificationHandler` (terminal output with colors)
- `FileNotificationHandler` (log to file)
- `CompositeNotificationHandler` (multiple handlers)

### examples.py
- usage examples
- demonstration scripts
- testing helpers

## data flow

```
┌─────────────┐
│   main.py   │  user runs application with flight identifiers
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  config.py  │  loads configuration from environment
└──────┬──────┘
       │
       ▼
┌──────────────┐
│ api_client.py│  creates flightaware api client
└──────┬───────┘
       │
       ▼
┌─────────────────┐
│flight_tracker.py│  initializes flight tracker
└────────┬────────┘
         │
         │  polling loop (every N seconds)
         │  ┌────────────────────────────┐
         └─▶│ 1. fetch current status    │
            │ 2. compare with previous   │
            │ 3. detect state changes    │
            │ 4. trigger notifications   │
            └────────┬───────────────────┘
                     │
                     ▼
            ┌─────────────────┐
            │notifications.py │  sends notifications
            └─────────────────┘
                     │
                     ▼
            ┌─────────────────┐
            │ console / file  │  user receives notification
            └─────────────────┘
```

## state change detection logic

```
old flight state    new flight state    →    event triggered
─────────────────────────────────────────────────────────────
no departure time   + actual departure   →    TAKEOFF
no arrival time     + actual arrival     →    LANDING
not delayed         + is delayed         →    DELAY
not early           + is early           →    AHEAD_OF_SCHEDULE
not cancelled       + cancelled          →    CANCELLED
not diverted        + diverted           →    DIVERTED
```

## class relationships

```
WingletApp
  ├── uses → Config
  ├── uses → FlightAwareClient
  ├── uses → FlightTracker
  └── uses → NotificationHandler(s)

FlightTracker
  ├── uses → FlightAwareClient
  ├── manages → FlightInfo collection
  └── notifies → NotificationHandler(s)

FlightAwareClient
  ├── fetches → FlightInfo
  └── parses → api response

NotificationHandler (abstract)
  ├── ConsoleNotificationHandler
  ├── FileNotificationHandler
  └── CompositeNotificationHandler
```

## design patterns used

1. **dependency injection**: components receive dependencies via constructor
2. **strategy pattern**: interchangeable notification handlers
3. **observer pattern**: callback registration for state changes
4. **composite pattern**: multiple notification handlers combined
5. **factory method**: config creation from environment
6. **context manager**: api client resource management

## coding standards applied

- **pep 8**: python style guide compliance
- **type hints**: comprehensive type annotations
- **docstrings**: google-style documentation
- **solid principles**: single responsibility, open/closed, etc.
- **error handling**: try/except blocks with specific exceptions
- **logging**: structured logging throughout
- **separation of concerns**: each module has distinct purpose
- **dry principle**: no code duplication
- **meaningful names**: descriptive variable and function names
- **lowercase documentation**: as requested, without articles

## extension points

easy to extend:

1. **add new notification methods**: inherit from `NotificationHandler`
2. **add new state changes**: extend `StateChange` enum
3. **customize thresholds**: modify delay/early thresholds
4. **add data persistence**: integrate database for history
5. **add api providers**: create alternate api clients
6. **add web interface**: build on top of existing classes

## testing considerations

recommended test coverage:

- unit tests for each module
- mock api responses for testing
- test state change detection logic
- test notification formatting
- test error handling paths
- integration tests with api (careful with rate limits)
