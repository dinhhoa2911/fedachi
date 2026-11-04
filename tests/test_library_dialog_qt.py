import importlib.util
import os
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from package_fixtures import make_package
from pet_app.packages.archive import check_cancel
from pet_app.packages.library import Library

HAS_QT = importlib.util.find_spec("PySide6") is not None
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if HAS_QT:
    from PySide6.QtCore import QEventLoop, QThread, QTimer
    from PySide6.QtGui import QCloseEvent
    from PySide6.QtWidgets import QApplication
    from pet_app.desktop.library_dialog import LibraryDialog


@unittest.skipUnless(HAS_QT, "Qt is unavailable")
class LibraryDialogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.library = Library(self.root / "library")
        self.dialog = LibraryDialog(self.library)
        self.addCleanup(self.dispose)

    def dispose(self):
        if self.dialog.worker:
            self.dialog.cancel_pending()
            self.dialog.worker.wait(5000)
            self.app.processEvents()
        self.dialog.hide()
        self.dialog.deleteLater()
        self.app.processEvents()

    def wait_for(self, predicate):
        if predicate():
            return
        loop, timer, deadline = QEventLoop(), QTimer(), QTimer()
        timer.timeout.connect(lambda: loop.quit() if predicate() else None)
        deadline.setSingleShot(True)
        deadline.timeout.connect(loop.quit)
        timer.start(10)
        deadline.start(5000)
        loop.exec()
        timer.stop()
        deadline.stop()
        self.assertTrue(predicate(), "Qt operation did not finish: " + self.dialog.status.text())

    def test_cancel_file_picker_and_selection_signal(self):
        with patch("pet_app.desktop.library_dialog.QFileDialog.getOpenFileName", return_value=("", "")):
            self.assertFalse(self.dialog.choose_file())
        self.assertFalse(self.dialog.busy)
        self.assertEqual(len(self.library.list_entries()), 1)
        selections = []
        self.dialog.activateRequested.connect(selections.append)
        self.dialog.activate_button.click()
        self.assertEqual(selections, ["sample-cat"])
        self.assertFalse(self.dialog.delete_button.isEnabled())

    def test_import_is_async_blocks_overlap_and_reports_error(self):
        source = make_package(self.root / "test.petpack")
        self.assertTrue(self.dialog.start_import(source))
        self.assertFalse(self.dialog.start_import(source))
        self.assertFalse(self.dialog.import_button.isEnabled())
        self.wait_for(lambda: not self.dialog.busy)
        self.assertEqual(self.dialog.selected_id(), "test-cat")
        self.assertEqual(self.dialog.list.count(), 2)
        self.assertTrue(self.dialog.activate_button.isEnabled())
        self.assertTrue(self.dialog.start_import(source))
        self.wait_for(lambda: not self.dialog.busy)
        self.assertIn("ID", self.dialog.status.text())
        self.assertEqual(len(self.library.list_entries()), 2)

    def test_worker_thread_gui_heartbeat_and_callback_thread(self):
        gate, ticks, result = threading.Event(), [], []
        timer = QTimer()
        timer.timeout.connect(lambda: ticks.append(1))
        timer.start(5)
        def work(cancel, progress):
            self.assertNotEqual(QThread.currentThread(), self.app.thread())
            while not gate.is_set():
                check_cancel(cancel)
                time.sleep(.005)
            return "ready"
        def completed(value):
            result.append((value, QThread.currentThread() == self.app.thread()))
        try:
            self.assertTrue(self.dialog.run_job(work, completed, "working"))
            QTimer.singleShot(100, gate.set)
            self.wait_for(lambda: not self.dialog.busy)
        finally:
            gate.set()
            timer.stop()
        self.assertGreater(len(ticks), 2)
        self.assertEqual(result, [("ready", True)])

    def test_close_app_cancels_import_waits_for_cleanup(self):
        from pet_app.desktop.window import PetWindow
        from pet_app.settings import Settings
        source = make_package(self.root / "test.petpack")
        window = PetWindow(Settings(), self.root / "settings.json", library=self.library)
        window.timer.stop()
        window.library_dialog = self.dialog
        self.dialog.busyChanged.connect(window._library_busy_changed)
        entered = threading.Event()
        def wait_cancel(manifest, cancel, progress):
            entered.set()
            while not cancel.is_set():
                time.sleep(.005)
            check_cancel(cancel)
        try:
            with patch("pet_app.packages.images.validate_images", side_effect=wait_cancel):
                self.dialog.start_import(source)
                self.wait_for(entered.is_set)
                event = QCloseEvent()
                window.closeEvent(event)
                self.assertFalse(event.isAccepted())
                self.wait_for(lambda: not self.dialog.busy)
            self.assertEqual(list(self.library.staging.iterdir()), [])
            self.assertEqual(list(self.library.pets.iterdir()), [])
            self.assertFalse(window.isVisible())
        finally:
            window._closing = False
            window.tray.hide()
            window.player.clear()
            self.app.aboutToQuit.disconnect(window.save_settings)
            window.deleteLater()
