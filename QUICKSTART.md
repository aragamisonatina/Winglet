# quick start guide

## setup (5 minutes)

1. **install dependencies**
```bash
pip install -r requirements.txt
```

2. **configure api key**
edit `.env` file and replace `your_api_key_here` with your actual flightaware api key

3. **test installation**
```bash
python main.py --help
```

## first flight tracking

track single flight (replace UAL123 with real flight number):
```bash
python main.py UAL123
```

application will:
- connect to flightaware api
- fetch current flight status
- monitor flight every 60 seconds
- display notifications when status changes

press `ctrl+c` to stop tracking

## example output

when flight takes off, you'll see:
```
==============================================================
[2025-11-27 14:30:00 UTC] flight notification
==============================================================
flight: UAL123
route: SFO → JFK
status: en_route
event: TAKEOFF
message: flight UAL123 has departed from SFO
scheduled departure: 2025-11-27 14:25 UTC
actual departure: 2025-11-27 14:28 UTC
==============================================================
```

## monitoring multiple flights

track multiple flights simultaneously:
```bash
python main.py UAL123 DAL456 SWA789
```

each flight monitored independently with separate notifications

## customizing polling interval

check flights more frequently (every 30 seconds):
```bash
python main.py --interval 30 UAL123
```

## saving notifications to file

save all notifications to file instead of console:
```bash
python main.py --notification file UAL123
```

or use both:
```bash
python main.py --notification both UAL123
```

notifications saved to `notifications.log`

## common issues

**"FLIGHTAWARE_API_KEY environment variable is required"**
- ensure `.env` file exists
- verify api key is set correctly
- no quotes needed around api key in `.env`

**"could not find flight XXX"**
- verify flight number is correct
- ensure flight is scheduled for today
- check flight exists in flightaware system

**api rate limit errors**
- increase polling interval: `--interval 120`
- check api plan limits
- reduce number of tracked flights

## tips

- use actual flight numbers from flight tracking websites
- flight identifiers are typically 3-letter airline code + flight number (e.g., UAL123)
- monitor flights scheduled within 24 hours for best results
- enable debug logging to troubleshoot: `--log-level DEBUG`

## next steps

- read full documentation in `README.md`
- check logs in `winglet.log` for detailed information
- experiment with different notification methods
- adjust polling interval based on your needs
