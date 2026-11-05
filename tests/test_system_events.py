import unittest
from pet_app.domain.system_events import session_event


class SystemEventTests(unittest.TestCase):
    def test_only_known_power_and_lock_messages_change_session(self):
        self.assertEqual(session_event(0x218, 4), "sleep")
        for reason in (6, 7, 18):
            self.assertEqual(session_event(0x218, reason), "wake")
        self.assertEqual(session_event(0x2b1, 7), "lock")
        self.assertEqual(session_event(0x2b1, 8), "unlock")
        self.assertIsNone(session_event(0x218, 99))
        self.assertIsNone(session_event(1, 7))
