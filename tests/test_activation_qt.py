import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
import weakref
from unittest.mock import patch

from package_fixtures import SAMPLE, make_package
from pet_app.packages.library import Library
from pet_app.settings import Settings

HAS_QT = importlib.util.find_spec("PySide6") is not None
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if HAS_QT:
    from PySide6.QtCore import QEventLoop, QTimer
    from PySide6.QtWidgets import QApplication
    from pet_app.desktop.window import PetWindow


@unittest.skipUnless(HAS_QT, "Qt is unavailable")
class ActivationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.library = Library(self.root / "library")
        self.path = self.root / "settings.json"
        self.entry = self.library.import_package(make_package(self.root / "test.petpack"))
        self.windows = []
        self.addCleanup(self.dispose)

    def dispose(self):
        for window in self.windows:
            if window.library_dialog and window.library_dialog.worker:
                window.library_dialog.cancel_pending()
                window.library_dialog.worker.wait(5000)
                self.app.processEvents()
            window.timer.stop()
            window.tray.hide()
            self.app.aboutToQuit.disconnect(window.save_settings)
            window.player.clear()
            window.hide()
            window.deleteLater()
        self.app.processEvents()

    def window(self, settings=None, override=None):
        window = PetWindow(settings or Settings.load(self.path), self.path, override, self.library)
        window.timer.stop()
        self.windows.append(window)
        return window

    def wait(self, window):
        panel = window.library_ui()
        loop, poll, deadline = QEventLoop(), QTimer(), QTimer()
        poll.timeout.connect(lambda: loop.quit() if not panel.busy else None)
        deadline.setSingleShot(True)
        deadline.timeout.connect(loop.quit)
        poll.start(10)
        deadline.start(5000)
        loop.exec()
        poll.stop()
        deadline.stop()
        self.assertFalse(panel.busy, panel.status.text())

    def test_activate_persists_restarts_and_releases_old_frames(self):
        window = self.window()
        old = weakref.ref(next(iter(window.player._frames.values())))
        size = window.width()
        self.assertTrue(window.activate_pet("test-cat"))
        self.wait(window)
        self.assertEqual(window.active_pet_id, "test-cat")
        self.assertEqual(Settings.load(self.path).selected_pet_id, "test-cat")
        self.assertEqual(window.width(), size)
        self.assertIsNone(old())
        restarted = self.window()
        self.assertEqual(restarted.player.manifest.pet_id, "test-cat")
        self.assertEqual(restarted.active_pet_id, "test-cat")

    def test_corrupt_activation_keeps_old_set_and_startup_falls_back(self):
        frame = self.entry.root / "animations/walk/000.png"
        frame.write_bytes(frame.read_bytes()[:33])
        window = self.window()
        previous = window.player.manifest
        window.activate_pet("test-cat")
        self.wait(window)
        self.assertIs(window.player.manifest, previous)
        self.assertEqual(window.active_pet_id, "sample-cat")
        self.assertIn("decode", window.library_ui().status.text())
        broken_choice = Settings(selected_pet_id="test-cat")
        restarted = self.window(broken_choice)
        self.assertEqual(restarted.active_pet_id, "sample-cat")

    def test_old_settings_cli_override_and_missing_choice(self):
        self.path.write_text(json.dumps({"x": 120, "size": 180, "on_top": False}))
        old = Settings.load(self.path)
        self.assertEqual(old.selected_pet_id, "sample-cat")
        self.assertFalse(old.on_top)
        selected = Settings(selected_pet_id="test-cat")
        selected.save(self.path)
        window = self.window(Settings.load(self.path), SAMPLE)
        self.assertEqual(window.player.manifest.pet_id, "sample-cat")
        self.assertIsNone(window.active_pet_id)
        window.save_settings()
        self.assertEqual(Settings.load(self.path).selected_pet_id, "test-cat")
        invalid = self.window(Settings.load(self.path), self.root / "missing-cli")
        self.assertFalse(invalid.player.using_png)
        invalid.save_settings()
        self.assertEqual(Settings.load(self.path).selected_pet_id, "test-cat")
        missing = self.window(Settings(selected_pet_id="missing-library-id"))
        self.assertEqual(missing.active_pet_id, "sample-cat")

    def test_switch_between_different_anchors_keeps_screen_anchor(self):
        def change(manifest, files):
            for animation in manifest["animations"].values():
                animation["anchor"] = [70, 140]
        self.library.import_package(make_package(self.root / "other.petpack", "other-cat", change))
        window = self.window()
        old = window.player.geometry(window.width())
        original = window.x() + old.anchor_x, window.y() + old.anchor_y
        window.activate_pet("other-cat")
        self.wait(window)
        new = window.player.geometry(window.width())
        self.assertAlmostEqual(window.x() + new.anchor_x, original[0], delta=.51)
        self.assertAlmostEqual(window.y() + new.anchor_y, original[1], delta=.51)

    def test_adopt_refuses_pixmap_creation_on_worker(self):
        from pet_app.packages.images import prepare_pet
        window = self.window()
        prepared = prepare_pet(SAMPLE)
        panel = window.library_ui()
        panel.run_job(lambda cancel, progress: window.player.adopt(prepared), lambda result: None, "test")
        self.wait(window)
        self.assertIn("GUI thread", panel.status.text())
        self.assertEqual(window.active_pet_id, "sample-cat")

    def test_delete_active_switches_sample_before_remove_and_restarts(self):
        window = self.window()
        window.activate_pet("test-cat")
        self.wait(window)
        original_delete = self.library.delete
        def remove(pet_id, cancel):
            self.assertEqual(window.active_pet_id, "sample-cat")
            self.assertEqual(window.player.manifest.pet_id, "sample-cat")
            return original_delete(pet_id, cancel)
        with patch.object(window, "confirm_delete", return_value=True), patch.object(self.library, "delete", side_effect=remove):
            self.assertTrue(window.delete_pet("test-cat"))
            self.wait(window)
        self.assertIsNone(self.library.get("test-cat"))
        self.assertEqual(Settings.load(self.path).selected_pet_id, "sample-cat")
        self.assertEqual(self.window().active_pet_id, "sample-cat")

    def test_cancel_delete_inactive_delete_and_failure_stay_usable(self):
        window = self.window()
        with patch.object(window, "confirm_delete", return_value=False):
            self.assertFalse(window.delete_pet("test-cat"))
        self.assertIsNotNone(self.library.get("test-cat"))
        self.assertFalse(window.delete_pet("sample-cat"))
        with patch.object(window, "confirm_delete", return_value=True), patch.object(Path, "rename", side_effect=PermissionError("locked")):
            self.assertTrue(window.delete_pet("test-cat"))
            self.wait(window)
        self.assertIsNotNone(self.library.get("test-cat"))
        self.assertEqual(window.active_pet_id, "sample-cat")
        with patch.object(window, "confirm_delete", return_value=True):
            self.assertTrue(window.delete_pet("test-cat"))
            self.wait(window)
        self.assertIsNone(self.library.get("test-cat"))

    def test_ui_import_select_reopen_delete_flow(self):
        source = make_package(self.root / "flow.petpack", "flow-cat")
        window = self.window()
        panel = window.library_ui()
        with patch("pet_app.desktop.library_dialog.QFileDialog.getOpenFileName", return_value=(str(source), "")):
            panel.import_button.click()
            self.wait(window)
        self.assertEqual(panel.selected_id(), "flow-cat")
        panel.activate_button.click()
        self.wait(window)
        self.assertEqual(window.active_pet_id, "flow-cat")
        reopened = self.window()
        self.assertEqual(reopened.active_pet_id, "flow-cat")
        library_ui = reopened.library_ui()
        self.assertEqual(library_ui.selected_id(), "flow-cat")
        with patch.object(reopened, "confirm_delete", return_value=True):
            library_ui.delete_button.click()
            self.wait(reopened)
        self.assertEqual(reopened.active_pet_id, "sample-cat")
        self.assertIsNone(self.library.get("flow-cat"))
        self.assertEqual(list(self.library.staging.iterdir()), [])

    def test_settings_write_failure_reported_without_losing_live_pet(self):
        window = self.window()
        with patch.object(Settings, "save", side_effect=PermissionError("read only")):
            window.activate_pet("test-cat")
            self.wait(window)
        self.assertEqual(window.active_pet_id, "test-cat")
        self.assertIn("không lưu", window.library_ui().status.text())

    def test_delete_cli_pet_preserves_other_saved_choice(self):
        self.library.import_package(make_package(self.root / "other.petpack", "other-cat"))
        selected = Settings(selected_pet_id="other-cat")
        selected.save(self.path)
        window = self.window(selected, self.entry.root)
        self.assertIsNone(window.active_pet_id)
        with patch.object(window, "confirm_delete", return_value=True):
            window.delete_pet("test-cat")
            self.wait(window)
        self.assertEqual(window.active_pet_id, "sample-cat")
        self.assertEqual(Settings.load(self.path).selected_pet_id, "other-cat")
        self.assertIsNone(self.library.get("test-cat"))
