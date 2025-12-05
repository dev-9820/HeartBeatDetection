from datetime import datetime, timedelta
from typing import List, Dict, Any


class HeartbeatProcessor:
    def __init__(self, expected_interval_seconds: int, allowed_misses: int):
        self.expected_interval = expected_interval_seconds
        self.allowed_misses = allowed_misses

    def parse_timestamp(self, ts: str):
        try:
            return datetime.fromisoformat(ts.replace("Z", "+00:00"))
        except Exception:
            return None

    def is_valid_event(self, event: Dict[str, Any]) -> bool:
        if not isinstance(event, dict):
            return False
        if "service" not in event or "timestamp" not in event:
            return False
        return self.parse_timestamp(event["timestamp"]) is not None

    def process(self, events: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        # Filter & validate events
        valid_events = [e for e in events if self.is_valid_event(e)]

        # Group by service
        services = {}
        for e in valid_events:
            services.setdefault(e["service"], []).append(e)

        alerts = []

        for service, evts in services.items():
            # Sort chronologically
            evts.sort(key=lambda x: self.parse_timestamp(x["timestamp"]))

            alert_triggered = False
            prev_time = None

            for evt in evts:
                current_time = self.parse_timestamp(evt["timestamp"])

                if prev_time is not None:
                    gap_seconds = (current_time - prev_time).total_seconds()

                    # If gap large → calculate missed cycles
                    expected_gap = self.expected_interval * (self.allowed_misses + 1)

                    if gap_seconds >= expected_gap and not alert_triggered:
                        # first missed heartbeat
                        first_missed_at = prev_time + timedelta(seconds=self.expected_interval)
                        alerts.append({
                            "service": service,
                            "alert_at": first_missed_at.isoformat().replace("+00:00", "Z")
                        })
                        alert_triggered = True

                prev_time = current_time

        return alerts
