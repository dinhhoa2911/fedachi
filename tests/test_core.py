import json
from pathlib import Path
import random
import tempfile
import unittest
from pet_app.domain.behavior import Behavior, State
from pet_app.settings import Settings


class BehaviorTests(unittest.TestCase):
    def test_expiry_changes_state(self):
        behavior = Behavior(random.Random(1))
        behavior.tick(10)
        self.assertNotEqual(behavior.state, State.IDLE)
        self.assertGreater(behavior.remaining, 0)

    def test_drag_never_changes_automatically(self):
        behavior = Behavior()
        behavior.set_state(State.DRAG)
        behavior.tick(100)
        self.assertEqual(behavior.state, State.DRAG)

    def test_manual_mode_holds_action(self):
        behavior = Behavior()
        behavior.automatic = False
        behavior.set_state(State.SLEEP)
        behavior.tick(100)
        self.assertEqual(behavior.state, State.SLEEP)


class SettingsTests(unittest.TestCase):
    def test_roundtrip_and_corruption(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            original = Settings(-100, 50, 240, False)
            original.save(path)
            self.assertEqual(Settings.load(path), original)
            path.write_text("broken", encoding="utf-8")
            self.assertEqual(Settings.load(path), Settings())

    def test_invalid_values_and_size_limit(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            path.write_text(json.dumps({"x": "invalid", "size": 99999, "on_top": "false"}))
            settings = Settings.load(path)
            self.assertEqual(settings.x, 100)
            self.assertEqual(settings.size, 320)
            self.assertTrue(settings.on_top)


if __name__ == "__main__":
    unittest.main()
