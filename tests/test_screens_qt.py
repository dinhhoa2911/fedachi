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
    from PySide6.QtCore import QObject, QRect, Signal
    from PySide6.QtWidgets import QApplication
    from pet_app.desktop.window import PetWindow

    class FakeScreen(QObject):
        availableGeometryChanged = Signal(QRect)
        geometryChanged = Signal(QRect)
        logicalDotsPerInchChanged = Signal(float)

        def __init__(self, rectangle):
            super().__init__()
            self.area = rectangle

        def availableGeometry(self):
            return self.area

        def devicePixelRatio(self):
            raise AssertionError("Do not multiply Qt logical geometry by DPR")


@unittest.skipUnless(HAS_QT, "Qt unavailable")
class ScreenQtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_topology_work_area_and_dpi_signals_reconcile(self):
        with tempfile.TemporaryDirectory() as directory:
            window = PetWindow(Settings(), Path(directory) / "settings.json")
            window.timer.stop()
            left, right = FakeScreen(QRect(-1280, 0, 1280, 984)), FakeScreen(QRect(0, 0, 1920, 1040))
            try:
                with patch("pet_app.desktop.window.QApplication.screens", return_value=[left, right]):
                    window._screen_topology_changed()
                    window.move(-500, 800)
                    left.area = QRect(-1280, 0, 1280, 640)
                    left.availableGeometryChanged.emit(left.area)
                    self.app.processEvents()
                    self.assertEqual(window.y(), 460)
                    left.logicalDotsPerInchChanged.emit(144)
                    self.app.processEvents()
                    self.assertEqual(window.width(), 180)
                with patch("pet_app.desktop.window.QApplication.screens", return_value=[right]):
                    window._screen_topology_changed(left)
                    self.app.processEvents()
                    self.assertEqual(window.x(), 0)
                    self.assertGreaterEqual(window.y(), 0)
            finally:
                window.screen_timer.stop()
                window.tray.hide()
                self.app.aboutToQuit.disconnect(window.save_settings)
                window.player.clear()
                window.deleteLater()
                self.app.processEvents()
