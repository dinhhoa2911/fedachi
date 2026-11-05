import importlib.util
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from pet_app.settings import Settings

HAS_QT = importlib.util.find_spec("PySide6") is not None
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if HAS_QT:
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
    from pet_app.desktop.window import PetWindow
    from pet_app.domain.behavior import State


@unittest.skipUnless(HAS_QT, "Qt unavailable")
class DailyControlsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "settings.json"
        self.window = PetWindow(Settings(), self.path)
        self.window.show()
        self.window.timer.stop()
        self.app.processEvents()
        self.addCleanup(self.dispose)

    def dispose(self):
        self.window.timer.stop()
        self.window.tray_watchdog.stop()
        self.window.tray.hide()
        self.app.aboutToQuit.disconnect(self.window.save_settings)
        self.window.player.clear()
        self.window.hide()
        self.window.deleteLater()
        self.app.processEvents()

    def test_pause_freezes_behavior_timeline_and_still_allows_drag(self):
        window = self.window
        window.behavior.set_state(State.WALK)
        window.set_paused(True)
        remaining, elapsed, position = window.behavior.remaining, window.clock.elapsed, window.pos()
        with patch("pet_app.desktop.window.time.monotonic", return_value=window.last_tick + 300):
            window.tick()
        self.assertEqual((window.behavior.remaining, window.clock.elapsed, window.pos()), (remaining, elapsed, position))
        self.assertFalse(window.timer.isActive())
        QTest.mousePress(window, Qt.MouseButton.LeftButton, pos=QPoint(90, 100))
        QTest.mouseMove(window, QPoint(100, 110))
        QTest.mouseRelease(window, Qt.MouseButton.LeftButton, pos=QPoint(100, 110))
        self.assertNotEqual(window.pos(), position)
        self.assertTrue(window.clock.paused)
        self.assertIsNone(window.drag_offset)
        window.set_paused(False)
        self.assertTrue(window.timer.isActive())
        self.assertEqual(window.clock.elapsed, elapsed)

    def test_hide_show_preserves_pause_and_never_persists_temporary_flags(self):
        window = self.window
        window.set_paused(True)
        with patch.object(window, "can_hide", return_value=True):
            self.assertTrue(window.set_pet_hidden(True))
        self.assertFalse(window.isVisible())
        self.assertFalse(window.timer.isActive())
        window.toggle_top(False)
        self.assertFalse(window.isVisible())
        window.set_pet_hidden(False)
        self.assertTrue(window.isVisible())
        self.assertTrue(window.clock.paused)
        self.assertFalse(window.timer.isActive())
        window.set_automatic(False)
        window.save_settings()
        reopened = Settings.load(self.path)
        self.assertFalse(reopened.automatic)
        self.assertFalse(hasattr(reopened, "paused"))

    def test_no_tray_cannot_hide_and_lost_tray_recovers(self):
        window = self.window
        with patch.object(window, "can_hide", return_value=False):
            self.assertFalse(window.set_pet_hidden(True))
            self.assertTrue(window.isVisible())
        with patch.object(window, "can_hide", return_value=True):
            window.set_pet_hidden(True)
        with patch.object(window, "can_hide", return_value=False):
            window._check_tray()
        self.assertTrue(window.isVisible())
        self.assertFalse(window.clock.hidden)

    def test_returned_tray_is_registered_and_hiding_reenabled_on_menu(self):
        window = self.window
        window.hide_action.setEnabled(False)
        with patch("pet_app.desktop.window.QSystemTrayIcon.isSystemTrayAvailable", return_value=True), \
                patch.object(window.tray, "isVisible", side_effect=[False, True]), \
                patch.object(window.tray, "show") as show:
            window.menu.aboutToShow.emit()
        show.assert_called_once()
        self.assertTrue(window.hide_action.isEnabled())

    def test_resume_rebases_elapsed_and_restart_keeps_only_durable_settings(self):
        window = self.window
        window.set_automatic(False)
        window.change_size(240)
        window.set_paused(True)
        with patch.object(window, "can_hide", return_value=True):
            window.set_pet_hidden(True)
        window.save_settings()
        restarted = PetWindow(Settings.load(self.path), self.path)
        try:
            restarted.show()
            self.assertFalse(restarted.behavior.automatic)
            self.assertEqual(restarted.width(), 240)
            self.assertFalse(restarted.clock.paused)
            self.assertFalse(restarted.clock.hidden)
            self.assertTrue(restarted.isVisible())
        finally:
            restarted.timer.stop()
            restarted.tray.hide()
            self.app.aboutToQuit.disconnect(restarted.save_settings)
            restarted.hide()
            restarted.player.clear()
            restarted.deleteLater()

    def test_sleep_lock_resume_preserves_pause_and_does_not_jump(self):
        window = self.window
        window.behavior.set_state(State.WALK)
        window.set_paused(True)
        original = window.pos(), window.clock.elapsed, window.behavior.remaining
        window.handle_system_event("lock")
        window.handle_system_event("sleep")
        with patch("pet_app.desktop.window.time.monotonic", return_value=window.last_tick + 3600):
            window.tick()
            window.handle_system_event("wake")
        self.assertTrue(window.clock.suspended)  # Still locked.
        window.handle_system_event("unlock")
        self.assertTrue(window.clock.paused)
        self.assertEqual((window.pos(), window.clock.elapsed, window.behavior.remaining), original)
        window.set_paused(False)
        self.assertTrue(window.timer.isActive())
        self.assertTrue(window.clock.running)

    def test_auto_updates_keep_no_focus_flags_and_alpha_hit_mask(self):
        window = self.window
        with patch.object(window, "activateWindow", side_effect=AssertionError("Do not steal focus")):
            window.tick()
            window._reconcile_screens()
            window.repaint()
        self.assertEqual(window.focusPolicy(), Qt.FocusPolicy.NoFocus)
        self.assertTrue(window.windowFlags() & Qt.WindowType.WindowDoesNotAcceptFocus)
        self.assertTrue(window.testAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating))
        self.assertFalse(window.mask().contains(QPoint(0, 0)))
        self.assertTrue(window.mask().contains(QPoint(90, 100)))

    def test_render_cache_invalidates_for_direction_size_and_reloaded_set(self):
        from pet_app.desktop.window import SAMPLE_PET
        window = self.window
        window.repaint()
        with patch.object(window.player, "paint", wraps=window.player.paint) as paint:
            window.repaint()
            window.repaint()
            self.assertEqual(paint.call_count, 0)
            window.behavior.direction *= -1
            window._refresh_frame()
            window.repaint()
            self.assertEqual(paint.call_count, 1)
            window.change_size(240)
            window.repaint()
            self.assertEqual(paint.call_count, 2)
            window.player.load(SAMPLE_PET)
            window._refresh_frame()
            window.repaint()
            self.assertEqual(paint.call_count, 3)

    def test_paint_only_draws_prepared_frame_without_changing_mask(self):
        self.window.set_state(State.SLEEP)
        self.app.processEvents()
        with patch.object(self.window, "setMask", wraps=self.window.setMask) as mask, \
             patch.object(self.window.player, "paint", wraps=self.window.player.paint) as prepare:
            self.window.repaint()
            mask.assert_not_called()
            prepare.assert_not_called()

    def test_tick_only_requests_repaint_for_new_frame_and_discards_resume_gap(self):
        window = self.window
        window.behavior.automatic = False
        start = window.last_tick
        with patch.object(window, "update") as update:
            for offset in (.01, .02, .1, 3600):
                with patch("pet_app.desktop.window.time.monotonic", return_value=start + offset):
                    window.tick()
            self.assertEqual(update.call_count, 1)  # Initial frame prepared before showing.
        self.assertAlmostEqual(window.clock.elapsed, .1, delta=.00001)
