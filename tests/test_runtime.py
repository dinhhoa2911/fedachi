import json
from pathlib import Path
import tempfile
import unittest

from pet_app.domain.runtime import SessionClock
from pet_app.settings import Settings


class RuntimeTests(unittest.TestCase):
    def test_pause_resume_does_not_add_wait_time(self):
        clock = SessionClock(10)
        clock.advance(10.05)
        clock.set_paused(True, 10.05)
        elapsed = clock.elapsed
        self.assertEqual(clock.advance(100), 0)
        clock.set_paused(False, 200)
        self.assertAlmostEqual(clock.elapsed, elapsed)
        self.assertAlmostEqual(clock.advance(200.03), .03)

    def test_hide_restores_pause_state_and_discards_gaps(self):
        clock = SessionClock(0)
        clock.set_paused(True, 0)
        clock.set_hidden(True, 0)
        clock.set_hidden(False, 100)
        self.assertTrue(clock.paused)
        self.assertFalse(clock.running)
        clock.set_paused(False, 100)
        self.assertEqual(clock.advance(3600), 0)
        self.assertAlmostEqual(clock.advance(3600.03), .03)

    def test_settings_persists_automatic_but_never_transient_flags(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            Settings(automatic=False).save(path)
            self.assertFalse(Settings.load(path).automatic)
            data = json.loads(path.read_text())
            self.assertNotIn("paused", data)
            self.assertNotIn("hidden", data)
            path.write_text(json.dumps({"size": 240, "automatic": "false", "paused": True, "hidden": True}))
            self.assertTrue(Settings.load(path).automatic)
