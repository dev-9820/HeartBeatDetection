import json
from heartbeat_processor import HeartbeatProcessor

EXPECTED_INTERVAL_SECONDS = 60
ALLOWED_MISSES = 3

def load_events(path: str):
    with open(path, "r") as f:
        return json.load(f)

def main():
    events = load_events("events.json")

    processor = HeartbeatProcessor(
        expected_interval_seconds=EXPECTED_INTERVAL_SECONDS,
        allowed_misses=ALLOWED_MISSES
    )

    alerts = processor.process(events)
    print(json.dumps(alerts, indent=2))

if __name__ == "__main__":
    main()
