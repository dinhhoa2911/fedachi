"""Window integration on Qt's offscreen platform; no desktop focus claims."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from test_manifest import SAMPLE

HAS_QT = importlib.util.find_spec("PySide6") is not None
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if HAS_QT:
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
    from pet_app.desktop.window import PetWindow
    from pet_app.domain.behavior import State
    from pet_app.settings import Settings


@unittest.skipUnless(HAS_QT, "PySide6 is not installed; window integration not verified")
class WindowQtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.windows = []
        self.addCleanup(self.dispose_windows)

    def dispose_windows(self):
        for window in self.windows:
            window.timer.stop()
            window.tray.hide()
            self.app.aboutToQuit.disconnect(window.save_settings)
            window.hide()
            window.player.clear()
            window.deleteLater()
        self.app.processEvents()

    def create_window(self, directory=None):
        window = PetWindow(Settings(), Path(self.temporary.name) / "settings.json", directory)
        self.windows.append(window)
        window.timer.stop()
        area = self.app.primaryScreen().availableGeometry()
        window.move(area.center() - QPoint(90, 90))
        window.show()
        self.app.processEvents()
        return window

    def anchor(self, window):
        geometry = window.player.geometry(window.width())
        return window.x() + geometry.anchor_x, window.y() + geometry.anchor_y

    def test_default_sample_states_and_resize_preserve_anchor(self):
        window = self.create_window()
        self.assertTrue(window.player.using_png, window.player.last_error)
        original = self.anchor(window)
        for state in (State.IDLE, State.WALK, State.SLEEP, State.DRAG):
            window.behavior.set_state(state)
            window.repaint()
            self.app.processEvents()
            self.assertEqual(window.player.timeline.state, state)
            self.assertEqual(self.anchor(window), original)
        for size in (120, 240, 180):
            window.change_size(size)
            for actual, expected in zip(self.anchor(window), original):
                self.assertAlmostEqual(actual, expected, delta=.51)

    def test_drag_and_release_through_qt_mouse_events(self):
        window = self.create_window()
        QTest.mousePress(window, Qt.MouseButton.LeftButton, pos=QPoint(90, 100))
        self.assertEqual(window.behavior.state, State.DRAG)
        self.assertIsNotNone(window.drag_offset)
        window.repaint()
        self.app.processEvents()
        self.assertEqual(window.player.timeline.state, State.DRAG)
        QTest.mouseRelease(window, Qt.MouseButton.LeftButton, pos=QPoint(90, 100))
        self.assertEqual(window.behavior.state, State.IDLE)
        self.assertIsNone(window.drag_offset)
        window.repaint()
        self.app.processEvents()
        self.assertEqual(window.player.timeline.state, State.IDLE)

    def test_walk_changes_window_position_and_direction_at_edge(self):
        window = self.create_window()
        window.behavior.automatic = False
        window.behavior.set_state(State.WALK)
        window.behavior.direction = 1
        previous = window.x()
        with patch("pet_app.desktop.window.time.monotonic", return_value=window.last_tick + .1):
            window.tick()
        self.assertGreater(window.x(), previous)
        area = window.screen().availableGeometry()
        window.move(area.right() - window.width() + 1, window.y())
        with patch("pet_app.desktop.window.time.monotonic", return_value=window.last_tick + .1):
            window.tick()
        self.assertEqual(window.behavior.direction, -1)
        window.repaint()
        self.assertEqual(window.player.timeline.state, State.WALK)

    def test_invalid_local_directory_uses_code_fallback(self):
        window = self.create_window(Path(self.temporary.name) / "missing")
        self.assertFalse(window.player.using_png)
        self.assertTrue(window.player.last_error)
        self.assertFalse(window.grab().isNull())

    def test_idle_only_local_pet_fallback_does_not_change_behavior(self):
        root = Path(self.temporary.name) / "idle-only"
        shutil.copytree(SAMPLE, root)
        data = json.loads((root / "manifest.json").read_text())
        data["animations"] = {"idle": data["animations"]["idle"]}
        (root / "manifest.json").write_text(json.dumps(data), encoding="utf-8")
        window = self.create_window(root)
        for state in (State.WALK, State.SLEEP, State.DRAG):
            window.behavior.set_state(state)
            window.repaint()
            self.app.processEvents()
            self.assertEqual(window.behavior.state, state)
            self.assertIs(window.player.manifest.animation_for(state), window.player.manifest.animations["idle"])

    def test_png_mask_has_transparent_corners_and_visible_body(self):
        window = self.create_window()
        window.repaint()
        mask = window.mask()
        self.assertFalse(mask.contains(QPoint(0, 0)))
        self.assertTrue(mask.contains(QPoint(90, 100)))
