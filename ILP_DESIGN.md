# winglet design document - ilp principles

## alignment with ilp coursework principles

winglet flight tracking application follows software engineering best practices taught in ilp (informatics large practical) course.

## rest-like architecture

while winglet consumes rest api (flightaware aeroapi), it demonstrates understanding of:

- **http communication**: proper use of http requests via `api_client.py`
- **json processing**: parsing and handling json responses from external api
- **error handling**: comprehensive exception handling for network failures
- **session management**: proper resource management with context managers

## separation of concerns

winglet follows solid principles extensively:

### single responsibility principle
- `api_client.py`: handles only api communication
- `flight_tracker.py`: manages flight state tracking logic
- `notifications.py`: handles notification delivery
- `config.py`: manages configuration
- `models.py`: defines data structures

### dependency injection
all components receive dependencies via constructor:
```python
# tracker depends on api client (injected)
tracker = FlightTracker(api_client)

# notifications injected into tracker
tracker.register_callback(notification_handler.send_notification)
```

### open/closed principle
- extensible notification system via abstract base class
- easy to add new notification methods without modifying existing code
- state change types defined as enums for easy extension

## design patterns (ilp lectures 3-5)

### strategy pattern
different notification strategies can be swapped:
- `ConsoleNotificationHandler`
- `FileNotificationHandler`
- `WindowsNotifier`
- `CompositeNotificationHandler`

### observer pattern
flight tracker notifies observers (callbacks) when state changes occur:
```python
tracker.register_callback(handler.send_notification)
# handler gets notified automatically on state changes
```

### composite pattern
`CompositeNotificationHandler` allows multiple handlers to work together:
```python
composite = CompositeNotificationHandler()
composite.add_handler(ConsoleNotificationHandler())
composite.add_handler(WindowsNotifier())
# both handlers receive same notification
```

### factory method
configuration creation from environment:
```python
config = Config.from_env()  # factory method
```

## error handling and resilience

### graceful degradation
- if windows notifications unavailable, app continues with console notifications
- if api call fails, error logged but tracking continues
- network failures don't crash application

### exception hierarchy
custom exceptions for specific error cases:
```python
class FlightAwareAPIError(Exception):
    """custom exception for api errors"""
```

### logging
comprehensive logging throughout:
- info level for normal operations
- warning for recoverable issues
- error for failures
- debug for detailed troubleshooting

## code quality practices

### type hints
full type annotations for better ide support and error catching:
```python
def get_flight_info(self, flight_ident: str) -> Optional[FlightInfo]:
```

### docstrings
consistent documentation format:
```python
def method_name(self, param: type) -> return_type:
    """
    brief description.
    
    args:
        param: parameter description
        
    returns:
        return value description
    """
```

### immutability where possible
use of dataclasses for data transfer objects:
```python
@dataclass
class FlightInfo:
    """immutable flight information container"""
```

## modularity and testability

### loose coupling
components depend on abstractions (interfaces) not concrete implementations:
- notification handlers implement abstract base class
- tracker depends on api client interface

### testability
design allows easy unit testing:
- api client can be mocked
- notification handlers can be replaced with test doubles
- state detection logic isolated in tracker

## resource management

### context managers
proper cleanup of resources:
```python
with FlightAwareClient(api_key) as client:
    # client automatically closed after use
```

### proper shutdown
graceful shutdown handling:
```python
try:
    # main loop
except KeyboardInterrupt:
    # cleanup
finally:
    shutdown()
```

## user experience

### clear feedback
- status displayed after each polling cycle
- progress indicators for operations
- meaningful error messages

### input validation
- flight identifier format validation
- helpful examples shown to user
- clear prompts and instructions

### non-blocking notifications
windows toast notifications don't interrupt workflow:
```python
self._toaster.show_toast(
    title=title,
    msg=message,
    duration=5,
    threaded=True  # non-blocking
)
```

## configuration management

### environment variables
sensitive data (api keys) stored in environment:
```python
FLIGHTAWARE_API_KEY=xxx  # not hardcoded
```

### sensible defaults
optional configuration with defaults:
```python
polling_interval: int = 60  # default value
```

## extensibility

easy to extend with new features:

1. **new notification methods**: inherit from `NotificationHandler`
2. **new state changes**: add to `StateChange` enum
3. **new data sources**: implement api client interface
4. **new tracking logic**: extend `FlightTracker`

## scalability considerations

while current implementation polls single api:

- session reuse for performance
- configurable polling intervals to manage load
- async-ready architecture (can add asyncio later)
- rate limit awareness

## ilp lecture topics demonstrated

### lecture 2: project structure
- clear directory layout
- separation of concerns
- modular design

### lecture 3: design patterns
- strategy pattern (notifications)
- observer pattern (callbacks)
- composite pattern (multiple handlers)

### lecture 4: software engineering practices
- solid principles
- dependency injection
- error handling
- logging

### lecture 5: code quality
- type hints
- documentation
- meaningful names
- no code smells

## contemporary practices

### gen-ai friendly
- clear structure makes code easy to understand and modify
- comprehensive docstrings help ai assistants
- type hints improve ai suggestions
- modular design enables targeted improvements

### maintainability
- readable code with clear intent
- comprehensive error messages
- detailed logging for debugging
- documentation at multiple levels

## conclusion

winglet demonstrates practical application of ilp principles:
- proper software architecture
- design patterns in practice
- code quality best practices
- user-focused design
- professional development practices

follows industry standards while remaining accessible and educational.
