## This project implements a heartbeat monitoring system that detects when a service fails to send its expected periodic heartbeat. 

## It includes:
- A HeartbeatProcessor class
- Full unit test coverage (test_heartbeat.py)
- Clear logic for missed heartbeats, unordered events, and malformed events

# Working Logic
The system receives a list of timestamped heartbeat events and must determine when a service has missed too many heartbeats.

## How “3 missed heartbeats” is defined

### It defines missing heartbeats based on:

- expected_interval_seconds = how often a heartbeat should arrive
- allowed_misses = how many consecutive heartbeats may be missed before triggering an alert

If:
```
expected_interval_seconds = 60
allowed_misses = 3
```

Then allowed time without a heartbeat is:
```
expected_gap = 60 × (3 + 1) = 240 seconds
```
Because missing 3 heartbeats means the 4th expected heartbeat is when an alert triggers. For Example:

Last successful heartbeat = 10:02
Expected next = 10:03
Service doesn't send until 10:06 which meana gap = 4 minutes

Alert fires at

10:02 + 60 seconds = 10:03 (first missed heartbeat)

## How unordered events are handled

Before processing, it sort all events chronologically:
```
evts.sort(key=lambda x: parsed_timestamp)
```
This ensures:
- Correct gap calculation
- Stable detection of first missed heartbeat

The test `` test_unordered_events `` verifies this behavior.

## How malformed events are treated

Eventa that are invalid like missing or bad format, There is a `` is_valid_event `` function that ensures the event is kept only if
- it contains both required keys
- The timestamp is valid
- It is a dictionary

otherwise, the event is silently ignored and never enter the processor's logic


# How to Run

Install Python (>=3.9)
Make sure Python is available:
```
python --version
```

Make Sure you have a sample_events.json with your Events data
Run the code to get the output alerts in console

```
python main.py
```
