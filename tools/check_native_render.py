"""Native Windows paint-region regression; only disposable widgets/profiles.

Also runs with a portable runtime (no unittest/host Python dependency).
WindowFromPoint probes OS hit routing without moving/clicking the user's mouse.
"""
import argparse
import ctypes
from ctypes import wintypes
import json
from pathlib import Path
import sys
import tempfile

from PySide6.QtCore import QPoint, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QWidget
from pet_app import __version__
from pet_app.desktop.window import PetWindow, SAMPLE_PET
from pet_app.packages.library import Library
from pet_app.settings import Settings


def run(report_path, petpack=None):
    app = QApplication.instance() or QApplication([])
    if sys.platform != "win32" or app.platformName() != "windows":
        raise RuntimeError("Requires QT_QPA_PLATFORM=windows on Windows")
    app.setQuitOnLastWindowClosed(False)
    result = {"version": __version__, "platform": app.platformName(), "ok": False,
              "profile": "temporary_only", "paint_events": 0, "first_paints": 0,
              "mask_changes_inside_paint": 0, "incomplete_first_paints": 0,
              "examples": [], "checks": {}, "native_hit_route_failures": 0}
    user = ctypes.WinDLL("user32", use_last_error=True)
    user.WindowFromPoint.argtypes = [wintypes.POINT]
    user.WindowFromPoint.restype = wintypes.HWND
    user.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
    user.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    windows = []
    def pump():
        for _ in range(3):
            app.processEvents()
    try:
        with tempfile.TemporaryDirectory(prefix="pet-native-render-") as temporary:
            root = Path(temporary)
            library = Library(root / "library")
            pet = library.import_package(petpack).root if petpack else SAMPLE_PET

            class Probe(PetWindow):
                last_painted_key = None

                def paintEvent(self, event):
                    before = self.mask()
                    super().paintEvent(event)
                    after = self.mask()
                    result["paint_events"] += 1
                    if before != after:
                        result["mask_changes_inside_paint"] += 1
                    if self._rendered_key != self.last_painted_key:
                        self.last_painted_key = self._rendered_key
                        result["first_paints"] += 1
                        missing = after.subtracted(event.region())
                        if not missing.isEmpty():
                            result["incomplete_first_paints"] += 1
                            if len(result["examples"]) < 5:
                                result["examples"].append({"state": self.behavior.state,
                                    "size": self.width(), "direction": self.behavior.direction,
                                    "missing_pixels": sum(r.width()*r.height() for r in missing)})

            background = QWidget()
            windows.append(background)
            background.setWindowFlags(Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint |
                                      Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.WindowDoesNotAcceptFocus)
            background.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
            window = Probe(Settings(size=180, automatic=False), root / "settings.json", pet, library)
            windows.append(window)
            window.timer.stop()
            area = app.primaryScreen().availableGeometry()
            window.move(area.center() - QPoint(90, 90))
            background.setGeometry(window.geometry())
            background.show()
            window.show()
            pump()

            def refresh():
                # Old 0.4.0 is intentionally supported as a negative control.
                if hasattr(window, "_refresh_frame"):
                    window._refresh_frame()
                else:
                    window.update(window.rect())
                pump()

            def hit_checks():
                background.setGeometry(window.geometry())
                background.raise_()
                window.raise_()
                pump()
                hwnd, underneath = int(window.winId()), int(background.winId())
                rect = wintypes.RECT()
                assert user.GetClientRect(hwnd, ctypes.byref(rect))
                sx, sy = rect.right/window.width(), rect.bottom/window.height()
                hits = {True: 0, False: 0}
                for y in range(5, window.height()-5, max(1, window.height()//9)):
                    for x in range(5, window.width()-5, max(1, window.width()//9)):
                        inside = window.mask().contains(QPoint(x, y))
                        point = wintypes.POINT(round(x*sx), round(y*sy))
                        assert user.ClientToScreen(hwnd, ctypes.byref(point))
                        target = user.WindowFromPoint(point)
                        if target != (hwnd if inside else underneath):
                            result["native_hit_route_failures"] += 1
                        hits[inside] += 1
                assert hits[True] and hits[False]
                return hits[True] + hits[False]

            hit_count = 0
            for size in (120, 180, 240):
                window.change_size(size)
                for state in ("idle", "walk", "sleep", "drag", "idle"):
                    window.behavior.set_state(state)
                    for direction in (-1, 1):
                        window.behavior.direction = direction
                        for _ in range(5):
                            window.clock.elapsed += .31
                            refresh()
                    hit_count += hit_checks()
            result["checks"]["frame_action_direction_size_native_regions"] = True
            result["checks"]["os_hit_route_points"] = hit_count
            window.set_paused(True)
            frozen = window.clock.elapsed
            window.tick()
            assert window.clock.elapsed == frozen and not window.timer.isActive()
            position = window.pos()
            # Targeted Qt mouse events stay inside our disposable widget.
            center = window.mask().boundingRect().center()
            QTest.mousePress(window, Qt.MouseButton.LeftButton, pos=center)
            QTest.mouseMove(window, center + QPoint(12, 8))
            QTest.mouseRelease(window, Qt.MouseButton.LeftButton, pos=center + QPoint(12, 8))
            pump()
            assert window.pos() != position and window.drag_offset is None and window.clock.paused
            assert window.behavior.state == "idle"
            hit_count += hit_checks()
            window.set_paused(False)
            assert window.timer.isActive() and window.clock.elapsed == frozen
            window.timer.stop()
            window.clock.elapsed += .31
            refresh()
            result["checks"]["drag_while_paused_resume"] = True
            result["checks"]["os_hit_route_points"] = hit_count
            result["ok"] = (result["first_paints"] >= 100 and
                            result["mask_changes_inside_paint"] == 0 and
                            result["incomplete_first_paints"] == 0 and
                            result["native_hit_route_failures"] == 0)
    except Exception as error:
        result["ok"] = False
        result["error_type"] = type(error).__name__
        result["error"] = str(error)
    finally:
        for widget in reversed(windows):
            if isinstance(widget, PetWindow):
                widget.timer.stop()
                widget.tray_watchdog.stop()
                widget.screen_timer.stop()
                widget._unregister_session_notifications()
                widget.tray.hide()
                app.aboutToQuit.disconnect(widget.save_settings)
            widget.hide()
            widget.deleteLater()
        pump()
    report_path = Path(report_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--petpack", type=Path)
    args = parser.parse_args()
    raise SystemExit(run(args.report, args.petpack))
