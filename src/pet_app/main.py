import argparse
import sys
from pathlib import Path
from PySide6.QtCore import QStandardPaths, QTimer
from PySide6.QtWidgets import QApplication
from pet_app.settings import Settings
from pet_app.desktop.window import PetWindow
from pet_app.packages.library import Library


def main():
    parser = argparse.ArgumentParser(description="Offline desktop companion")
    parser.add_argument("--smoke-test", action="store_true", help="Render briefly and exit")
    parser.add_argument("--pet-dir", type=Path, help="Local pet directory containing manifest.json and PNGs")
    args = parser.parse_args()
    app = QApplication([sys.argv[0]])
    app.setQuitOnLastWindowClosed(False)  # The pet/tray controls process lifetime.
    app.setOrganizationName("Itachi")
    app.setApplicationName("DesktopPet")
    path = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppConfigLocation)) / "settings.json"
    data_root = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation))
    if args.smoke_test:
        # Smoke tests must not modify a user's persisted settings.
        import tempfile
        temporary = tempfile.TemporaryDirectory()
        path = Path(temporary.name) / "settings.json"
        data_root = Path(temporary.name)
    library = Library(data_root / "library")
    window = PetWindow(Settings.load(path), path, args.pet_dir, library)
    window.show()
    if args.smoke_test:
        QTimer.singleShot(800, window.close)
    result = app.exec()
    if args.smoke_test:
        temporary.cleanup()
    return result


if __name__ == "__main__":
    raise SystemExit(main())
