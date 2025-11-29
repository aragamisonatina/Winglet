# testing flight status changes

## test_status_changes.py

this file demonstrates flight status change notifications without needing real api calls.

### what it does

simulates flight going through complete lifecycle:

1. **poll 1**: flight scheduled (2 hours from now)
2. **poll 2**: flight delayed by 30 minutes (triggers DELAY notification)
3. **poll 3**: flight departed (triggers TAKEOFF notification)
4. **poll 4**: flight en route
5. **poll 5**: flight landed 10 minutes early (triggers LANDING notification)

### how to run

```powershell
python test_status_changes.py
```

### expected output

you should see 3 notifications:
- delay notification (30 minute delay detected)
- takeoff notification (flight departed)
- landing notification (flight arrived)

each poll shows current status and runs every 10 seconds.

### why this is useful

- test notification system without api calls
- verify state change detection works
- demo for presentations/portfolio
- no api key needed for this test
- no rate limit concerns

### customization

edit `MockFlightAwareClient` class to simulate:
- different delays
- cancellations
- diversions
- multiple flights
- different timing

example:
```python
# change delay amount
estimated_dep = scheduled_dep + timedelta(minutes=45)  # 45 min delay
```

### integration with main app

mock client inherits from real `FlightAwareClient`, so tracker works identically.
only difference: returns simulated data instead of api responses.

### note

this demonstrates ilp principle of dependency injection - tracker doesn't know if it's using real or mock api client.
