import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import weakref
from unittest.mock import patch

from pet_app.settings import Settings
from tools.build_hamster_fixture import build_fixture
from package_fixtures import make_package

HAS_QT = importlib.util.find_spec("PySide6") is not None
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if HAS_QT:
    from PySide6.QtCore import QEventLoop, QPoint, Qt, QTimer
    from PySide6.QtGui import QImage, QPainter, QPixmap
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication, QWidget
    from pet_app.desktop.window import PetWindow, SAMPLE_PET
    from pet_app.packages.library import Library

    class Probe(PetWindow):
        def paintEvent(self, event):
            before = self.mask()
            super().paintEvent(event)
            after = self.mask()
            self.paint_records.append((before != after, self._rendered_key,
                                       not after.subtracted(event.region()).isEmpty()))


@unittest.skipUnless(HAS_QT, "Qt unavailable")
class CompanionDesktopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setQuitOnLastWindowClosed(False)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.fixture = build_fixture(self.root / "fixture")
        self.profile = self.root / "profile/settings.json"
        self.library = Library(self.root / "profile/library")
        self.window = Probe(Settings(selected_pet_id="remember-me", automatic=False),
                            self.profile, SAMPLE_PET, self.library)
        self.window.paint_records = []
        self.window.timer.stop()
        self.window.show()
        self.app.processEvents()
        self.addCleanup(self.dispose)

    def dispose(self):
        w = self.window
        if w.library_dialog and w.library_dialog.worker:
            w.library_dialog.cancel_pending()
            w.library_dialog.worker.wait(5000)
            self.app.processEvents()
        w.timer.stop()
        w.tray_watchdog.stop()
        w.screen_timer.stop()
        w._unregister_session_notifications()
        w.tray.hide()
        self.app.aboutToQuit.disconnect(w.save_settings)
        w._clear_companion()
        w.player.clear()
        w.hide()
        w.deleteLater()
        self.app.processEvents()

    def wait(self):
        panel = self.window.library_ui()
        loop, poll, deadline = QEventLoop(), QTimer(), QTimer()
        poll.timeout.connect(lambda: loop.quit() if not panel.busy else None)
        deadline.setSingleShot(True)
        deadline.timeout.connect(loop.quit)
        poll.start(5)
        deadline.start(5000)
        loop.exec()
        poll.stop()
        deadline.stop()
        self.window.timer.stop()
        self.assertFalse(panel.busy, panel.status.text())
        self.app.processEvents()

    def load(self):
        self.assertTrue(self.window.load_companion(self.fixture))
        self.wait()
        self.assertIsNotNone(self.window.companion, self.window.library_ui().status.text())

    def step(self, count=1):
        for _ in range(count):
            with patch("pet_app.desktop.window.time.monotonic", return_value=self.window.last_tick + .1):
                self.window.tick()
            self.app.processEvents()

    def test_menu_only_declared_actions_and_session_choice_preserved(self):
        w = self.window
        self.assertFalse(w.hamster_menu.menuAction().isVisible())
        self.load()
        self.assertEqual([a.text() for a in w.hamster_menu.actions()], ["Wheel Run"])
        self.assertTrue(w.hamster_menu.menuAction().isVisible())
        self.assertFalse(w.play_companion_action("tiny_kiss"))
        w.hamster_menu.actions()[0].trigger()
        self.assertEqual(w.companion.controller.active, "wheel_run")
        self.assertEqual(w.settings.selected_pet_id, "remember-me")
        self.assertIsNone(w.active_pet_id)
        self.assertEqual(w.companion.players["wheel_run"].cached_frame_count, 4)

    def test_wheel_runs_in_place_and_returns_idle_without_second_scheduler(self):
        self.load()
        w = self.window
        w.behavior.automatic = True
        w.set_state("walk")
        position = w.pos()
        self.assertTrue(w.play_companion_action("wheel_run"))
        self.step(10)
        elapsed = w.companion.controller.elapsed
        self.assertTrue(w.play_companion_action("wheel_run"))
        self.assertEqual(w.companion.controller.elapsed, elapsed)
        with patch("pet_app.packages.images.QImageReader", side_effect=AssertionError("No disk decoding per tick")):
            self.step(51)
        self.assertIsNone(w.companion.controller.active)
        self.assertEqual(w.behavior.state, "idle")
        self.assertEqual(w.pos(), position)
        self.assertIs(w._render_source()[0], w.player)

    def test_pause_hide_and_lock_freeze_clip_without_catchup(self):
        self.load()
        w = self.window
        w.play_companion_action("wheel_run")
        self.step(3)
        elapsed = w.companion.controller.elapsed
        w.set_paused(True)
        self.step(10)
        self.assertEqual(w.companion.controller.elapsed, elapsed)
        self.assertFalse(w.play_companion_action("wheel_run"))
        self.assertFalse(w.hamster_menu.menuAction().isEnabled())
        with patch.object(w, "can_hide", return_value=True):
            self.assertTrue(w.set_pet_hidden(True))
        w.set_paused(False)  # Still hidden.
        self.step(5)
        self.assertEqual(w.companion.controller.elapsed, elapsed)
        w.set_pet_hidden(False)
        w.handle_system_event("lock")
        w.handle_system_event("sleep")
        w.handle_system_event("wake")  # Still locked.
        self.step(5)
        self.assertEqual(w.companion.controller.elapsed, elapsed)
        w.handle_system_event("unlock")
        w.timer.stop()
        self.step()
        self.assertAlmostEqual(w.companion.controller.elapsed, elapsed+.1)

    def test_drag_cancels_wheel_even_when_paused(self):
        self.load()
        w = self.window
        w.play_companion_action("wheel_run")
        w.set_paused(True)
        center = w.mask().boundingRect().center()
        position = w.pos()
        QTest.mousePress(w, Qt.MouseButton.LeftButton, pos=center)
        self.assertIsNone(w.companion.controller.active)
        self.assertEqual(w.behavior.state, "drag")
        self.assertFalse(w.play_companion_action("wheel_run"))
        QTest.mouseMove(w, center+QPoint(12, 8))
        QTest.mouseRelease(w, Qt.MouseButton.LeftButton, pos=center+QPoint(12, 8))
        self.assertNotEqual(w.pos(), position)
        self.assertEqual(w.behavior.state, "idle")
        self.assertTrue(w.clock.paused)
        w.set_paused(False)
        w.timer.stop()
        self.assertIsNone(w.companion.controller.active)

    def test_direction_resize_alpha_and_paint_only_prepared_pixels(self):
        self.load()
        w = self.window
        w.play_companion_action("wheel_run")
        original = w.player.geometry(w.width())
        anchor = w.x()+original.anchor_x, w.y()+original.anchor_y
        for size in (120, 240, 180):
            w.change_size(size)
            after = w.player.geometry(w.width())
            self.assertAlmostEqual(w.x()+after.anchor_x, anchor[0], delta=.51)
            self.assertAlmostEqual(w.y()+after.anchor_y, anchor[1], delta=.51)
            for direction in (-1, 1):
                w.behavior.direction = direction
                self.step()
                player, state, elapsed, action = w._render_source()
                self.assertEqual(action, "wheel_run")
                expected = QPixmap(size, size)
                expected.fill(Qt.GlobalColor.transparent)
                painter = QPainter(expected)
                player.paint(painter, size, state, elapsed, direction)
                painter.end()
                def pixels(pixmap):
                    image = pixmap.toImage().convertToFormat(QImage.Format.Format_RGBA8888)
                    return bytes(image.constBits())
                self.assertEqual(pixels(w._rendered_image), pixels(expected))
                self.assertFalse(w.mask().contains(QPoint(0, 0)))
        with patch.object(w, "setMask", wraps=w.setMask) as mask:
            w.repaint()
            mask.assert_not_called()

    def test_switch_pet_clears_capabilities_and_releases_action_frames(self):
        self.load()
        w = self.window
        w.play_companion_action("wheel_run")
        old = weakref.ref(next(iter(w.companion.players["wheel_run"]._frames.values())))
        entry = self.library.import_package(make_package(self.root / "old-v1.petpack"))
        self.assertTrue(w.activate_pet(entry.pet_id))
        self.wait()
        self.assertIsNone(w.companion)
        self.assertFalse(w.hamster_menu.menuAction().isVisible())
        self.assertFalse(w.play_companion_action("wheel_run"))
        self.assertIsNone(old())
        self.assertEqual(Settings.load(self.profile).selected_pet_id, entry.pet_id)

    def test_failed_load_keeps_previous_companion_and_frames(self):
        self.load()
        w = self.window
        w.play_companion_action("wheel_run")
        previous = w.companion
        broken = self.fixture / "actions/wheel_run/000.png"
        broken.write_bytes(broken.read_bytes()[:33])
        self.assertTrue(w.load_companion(self.fixture))
        self.wait()
        self.assertIs(w.companion, previous)
        self.assertEqual(w.companion.controller.active, "wheel_run")
        self.assertTrue(w.library_ui().isVisible())  # Error is reviewable.

    def test_loading_while_paused_and_basic_commands_cancel_action(self):
        w = self.window
        w.set_paused(True)
        self.load()
        self.assertFalse(w.play_companion_action("wheel_run"))
        w.set_paused(False)
        w.timer.stop()
        self.assertTrue(w.play_companion_action("wheel_run"))
        w.set_state("sleep")
        self.assertIsNone(w.companion.controller.active)
        self.assertEqual(w.behavior.state, "sleep")
        self.assertTrue(w.play_companion_action("wheel_run"))
        w.set_state("walk")
        self.assertIsNone(w.companion.controller.active)
        self.assertEqual(w.behavior.state, "walk")

    def test_cli_fixture_smoke_and_mutually_exclusive_override(self):
        profile = self.root / "cli-profile"
        Settings(selected_pet_id="remember-me").save(profile / "settings.json")
        command = [sys.executable, "-m", "pet_app.main", "--companion-dir", str(self.fixture),
                   "--profile-dir", str(profile), "--smoke-test"]
        env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
        result = subprocess.run(command, env=env, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors="replace"))
        self.assertEqual(Settings.load(profile / "settings.json").selected_pet_id, "remember-me")
        result = subprocess.run(command + ["--pet-dir", str(SAMPLE_PET)], env=env,
                                capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 2)

    @unittest.skipUnless(os.environ.get("QT_QPA_PLATFORM") == "windows", "Requires native windows QPA")
    def test_native_new_action_regions_and_os_hit_routing(self):
        import ctypes
        from ctypes import wintypes
        self.load()
        w = self.window
        w.paint_records.clear()
        for size in (120, 180, 240):
            w.change_size(size)
            w.play_companion_action("wheel_run")
            for direction in (-1, 1):
                w.behavior.direction = direction
                self.step(15)
            w.set_state("idle")
            self.app.processEvents()
        first, previous, missing = 0, None, 0
        for changed_mask, key, incomplete in w.paint_records:
            self.assertFalse(changed_mask)
            if key != previous:
                first += 1
                missing += incomplete
                previous = key
        self.assertGreater(first, 60)
        self.assertEqual(missing, 0)
        w.play_companion_action("wheel_run")
        self.app.processEvents()
        background = QWidget()
        background.setWindowFlags(Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint |
                                  Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.WindowDoesNotAcceptFocus)
        background.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        background.setGeometry(w.geometry())
        try:
            background.show()
            background.raise_()
            w.raise_()
            self.app.processEvents()
            user = ctypes.WinDLL("user32")
            user.WindowFromPoint.argtypes = [wintypes.POINT]
            user.WindowFromPoint.restype = wintypes.HWND
            user.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
            user.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
            hwnd = int(w.winId())
            rect = wintypes.RECT()
            self.assertTrue(user.GetClientRect(hwnd, ctypes.byref(rect)))
            counts = {True: 0, False: 0}
            for y in range(5, w.height()-5, 20):
                for x in range(5, w.width()-5, 20):
                    inside = w.mask().contains(QPoint(x, y))
                    point = wintypes.POINT(round(x*rect.right/w.width()), round(y*rect.bottom/w.height()))
                    self.assertTrue(user.ClientToScreen(hwnd, ctypes.byref(point)))
                    self.assertEqual(user.WindowFromPoint(point), hwnd if inside else int(background.winId()))
                    counts[inside] += 1
            self.assertTrue(all(counts.values()))
            print(f"Companion native: {first} first paints, {missing} incomplete, {sum(counts.values())} hit points PASS")
        finally:
            background.hide()
            background.deleteLater()
