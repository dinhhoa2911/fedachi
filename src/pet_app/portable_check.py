"""Packaged end-to-end check, confined to a temporary profile and sample assets."""
import json
from pathlib import Path
import sys
import tempfile
import zipfile

from PySide6.QtCore import QEventLoop, QTimer
from PySide6.QtWidgets import QApplication
import PySide6
import shiboken6

from pet_app import __version__
from pet_app.desktop.window import PetWindow
from pet_app.packages.library import Library, SAMPLE_PET
from pet_app.settings import Settings


def wait(window):
    panel = window.library_ui()
    loop, poll, deadline = QEventLoop(), QTimer(), QTimer()
    poll.timeout.connect(lambda: loop.quit() if not panel.busy else None)
    deadline.setSingleShot(True)
    deadline.timeout.connect(loop.quit)
    poll.start(10)
    deadline.start(15000)
    loop.exec()
    poll.stop()
    deadline.stop()
    if panel.busy:
        panel.cancel_pending()
        panel.worker.wait(15000)
        QApplication.processEvents()
        raise RuntimeError("portable_check_timeout")


def run_check(destination):
    report = {"version": __version__, "ok": False, "checks": []}
    app = QApplication.instance()
    windows = []
    try:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            library = Library(root / "profile/library")
            settings = root / "profile/settings.json"
            package = root / "portable-test.petpack"
            data = json.loads((SAMPLE_PET / "manifest.json").read_text(encoding="utf-8"))
            data["id"], data["name"] = "portable-test", "Portable Test"
            with zipfile.ZipFile(package, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("manifest.json", json.dumps(data))
                for image in SAMPLE_PET.rglob("*.png"):
                    archive.write(image, image.relative_to(SAMPLE_PET).as_posix())
            entry = library.import_package(package)
            report["checks"].append("import_and_decode_png")
            window = PetWindow(Settings(size=240, automatic=False), settings, library=library)
            windows.append(window)
            window.timer.stop()
            assert window.player.using_png and window.player.cached_frame_count == 37
            assert window.activate_pet(entry.pet_id)
            wait(window)
            assert window.active_pet_id == entry.pet_id
            report["checks"].append("activate_and_save")
            again = PetWindow(Settings.load(settings), settings, library=library)
            windows.append(again)
            again.timer.stop()
            assert again.active_pet_id == entry.pet_id and again.width() == 240
            assert not again.behavior.automatic
            report["checks"].append("restart_restores_id_and_settings")
            override = PetWindow(Settings.load(settings), settings, SAMPLE_PET, library)
            windows.append(override)
            override.timer.stop()
            override.save_settings()
            assert Settings.load(settings).selected_pet_id == entry.pet_id
            report["checks"].append("cli_override_preserves_saved_choice")
            again.confirm_delete = lambda item: True  # Only this disposable test profile.
            assert again.delete_pet(entry.pet_id)
            wait(again)
            assert library.get(entry.pet_id) is None and again.active_pet_id == "sample-cat"
            assert not list(library.staging.iterdir())
            report["checks"].append("delete_active_switches_sample_and_cleans")
            bundle = Path(__file__).resolve().parents[2]
            bundled = (bundle / "runtime/python311._pth").is_file()
            report["bundled"] = bundled
            report["identity"] = {"organization": app.organizationName(), "application": app.applicationName()}
            report["runtime_isolated"] = bool(sys.flags.isolated)
            report["runtime_paths_owned"] = all(Path(path).resolve().is_relative_to(bundle) for path in sys.path if path)
            report["dependencies_owned"] = all(Path(module.__file__).resolve().is_relative_to(bundle)
                                                for module in (PySide6, shiboken6))
            report["plugin_paths_owned"] = all(Path(path).resolve().is_relative_to(bundle) for path in app.libraryPaths())
            if sys.platform == "win32":
                import ctypes
                from ctypes import wintypes
                kernel = ctypes.WinDLL("kernel32", use_last_error=True)
                kernel.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
                kernel.GetModuleHandleW.restype = wintypes.HMODULE
                kernel.GetModuleFileNameW.argtypes = [wintypes.HMODULE, wintypes.LPWSTR, wintypes.DWORD]
                kernel.GetModuleFileNameW.restype = wintypes.DWORD
                native = {}
                for name in ("python311.dll", "Qt6Core.dll", "Qt6Gui.dll", "Qt6Widgets.dll"):
                    handle = kernel.GetModuleHandleW(name)
                    buffer = ctypes.create_unicode_buffer(2048)
                    size = kernel.GetModuleFileNameW(handle, buffer, len(buffer)) if handle else 0
                    native[name] = bool(size and size < len(buffer) and Path(buffer.value).resolve().is_relative_to(bundle))
                report["native_dlls_owned"] = native
            if bundled:
                assert report["runtime_isolated"] and report["runtime_paths_owned"]
                assert report["dependencies_owned"] and report["plugin_paths_owned"]
                assert all(report.get("native_dlls_owned", {}).values())
                assert Path(sys.executable).resolve().is_relative_to(bundle / "runtime")
                report["checks"].append("no_external_python_source_or_qt_plugin_paths")
            report["ok"] = True
    except Exception as error:
        report["error_type"] = type(error).__name__
    finally:
        for window in windows:
            window.timer.stop()
            window.tray_watchdog.stop()
            window.screen_timer.stop()
            window.tray.hide()
            window.player.clear()
            window.hide()
            app.aboutToQuit.disconnect(window.save_settings)
            window.deleteLater()
        app.processEvents()
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return 0 if report["ok"] else 1
