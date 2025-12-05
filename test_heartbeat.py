import unittest
from heartbeat_processor import HeartbeatProcessor

class TestHeartbeats(unittest.TestCase):
    def setUp(self):
        self.p = HeartbeatProcessor(expected_interval_seconds=60, allowed_misses=3)

    def test_alert_trigger(self):
        events = [
            {"service": "email", "timestamp": "2025-08-04T10:00:00Z"},
            {"service": "email", "timestamp": "2025-08-04T10:01:00Z"},
            {"service": "email", "timestamp": "2025-08-04T10:02:00Z"},
            {"service": "email", "timestamp": "2025-08-04T10:06:00Z"},  # Missed 3 (03,04,05)
        ]
        alerts = self.p.process(events)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["alert_at"], "2025-08-04T10:03:00Z")

    def test_near_miss_no_alert(self):
        events = [
            {"service": "email", "timestamp": "2025-08-04T10:00:00Z"},
            {"service": "email", "timestamp": "2025-08-04T10:01:00Z"},
            {"service": "email", "timestamp": "2025-08-04T10:04:00Z"},  # Missed only 2 (02,03)
        ]
        alerts = self.p.process(events)
        self.assertEqual(len(alerts), 0)

    def test_unordered_events(self):
        events = [
            {"service": "email", "timestamp": "2025-08-04T10:06:00Z"},
            {"service": "email", "timestamp": "2025-08-04T10:01:00Z"},
            {"service": "email", "timestamp": "2025-08-04T10:00:00Z"},
            {"service": "email", "timestamp": "2025-08-04T10:02:00Z"},
        ]

        alerts = self.p.process(events)

        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["service"], "email")
        self.assertEqual(alerts[0]["alert_at"], "2025-08-04T10:03:00Z")

    def test_malformed_event(self):
        events = [
            {"service": "email"},  # missing timestamp
            {"timestamp": "2025-08-04T10:00:00Z"},  # missing service
            "not even a dict",  # invalid type
            {"service": "email", "timestamp": "bad-format"},
            {"service": "email", "timestamp": "2025-08-04T10:00:00Z"},
            {"service": "email", "timestamp": "2025-08-04T10:06:00Z"},
        ]
        alerts = self.p.process(events)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["alert_at"], "2025-08-04T10:01:00Z")


if __name__ == "__main__":
    unittest.main()
