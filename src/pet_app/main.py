import argparse
import os
import sys
from pathlib import Path
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtGui import QIcon
from pet_app import __version__
from pet_app.paths import ProfilePaths
from pet_app.settings import Settings
from pet_app.desktop.window import PetWindow, SAMPLE_PET
from pet_app.packages.library import Library
from pet_app.diagnostics import close_logging, configure_logging


def main():
    parser = argparse.ArgumentParser(description="Offline desktop companion")
    parser.add_argument("--smoke-test", action="store_true", help="Render briefly and exit")
    pets = parser.add_mutually_exclusive_group()
    pets.add_argument("--pet-dir", type=Path, help="Local pet directory containing manifest.json and PNGs")
    pets.add_argument("--companion-dir", type=Path, help="Explicit local companion.json directory; session-only")
    parser.add_argument("--profile-dir", type=Path, help="Explicit separate profile; default AppData identity is unchanged")
    operations = parser.add_mutually_exclusive_group()
    operations.add_argument("--self-test-report", type=Path, help="Run isolated portable checks and write JSON; never uses the personal profile")
    operations.add_argument("--backup-to", type=Path, help="Back up managed settings/library only, to a new .fetibak file")
    operations.add_argument("--restore-from", type=Path, help="Validate and restore a backup to a NEW profile only")
    parser.add_argument("--operation-report", type=Path, help="Write non-sensitive backup/restore result JSON instead of a dialog")
    args = parser.parse_args()
    if args.operation_report and not (args.backup_to or args.restore_from):
        parser.error("--operation-report requires --backup-to or --restore-from")
    if args.smoke_test and (args.backup_to or args.restore_from or args.self_test_report):
        parser.error("Smoke and profile operations are separate modes")
    if args.self_test_report:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication([sys.argv[0]])
    app.setQuitOnLastWindowClosed(False)  # The pet/tray controls process lifetime.
    app.setOrganizationName("Itachi")
    app.setApplicationName("DesktopPet")
    app.setApplicationVersion(__version__)
    icon = Path(__file__).resolve().parent / "assets/app.ico"
    if icon.exists():
        app.setWindowIcon(QIcon(str(icon)))
    if args.self_test_report:
        from pet_app.portable_check import run_check
        return run_check(args.self_test_report)
    paths = ProfilePaths.resolve(args.profile_dir)
    if args.backup_to or args.restore_from:
        import json
        from pet_app.backup import backup_profile, restore_profile
        result = {"version": __version__, "operation": "backup" if args.backup_to else "restore", "ok": False}
        try:
            if args.backup_to:
                backup_profile(paths, args.backup_to)
            else:
                restore_profile(args.restore_from, paths)
            result["ok"] = True
            message = "Đã sao lưu." if args.backup_to else "Đã khôi phục vào profile mới. Mở app với cùng --profile-dir để dùng."
        except Exception as error:
            result["error_type"] = type(error).__name__
            message = str(error)
        if args.operation_report:
            args.operation_report.parent.mkdir(parents=True, exist_ok=True)
            with args.operation_report.open("x", encoding="utf-8") as stream:
                json.dump(result, stream, indent=2)
        elif result["ok"]:
            QMessageBox.information(None, "FetiDachi", message)
        else:
            box = QMessageBox()
            from PySide6.QtCore import Qt
            box.setTextFormat(Qt.TextFormat.PlainText)
            box.setWindowTitle("FetiDachi")
            box.setText("Không hoàn tất thao tác: " + message)
            box.exec()
        return 0 if result["ok"] else 1
    path, data_root = paths.settings, paths.data
    if args.smoke_test:
        # Smoke tests must not modify a user's persisted settings.
        import tempfile
        temporary = tempfile.TemporaryDirectory()
        path = Path(temporary.name) / "settings.json"
        data_root = Path(temporary.name)
    configure_logging(data_root / "logs")
    library = Library(data_root / "library")
    initial_pet = SAMPLE_PET if args.companion_dir else args.pet_dir
    window = PetWindow(Settings.load(path), path, initial_pet, library)
    window.show()
    if args.companion_dir:
        window.load_companion(args.companion_dir)
    if args.smoke_test:
        QTimer.singleShot(800, window.close)
    result = app.exec()
    close_logging()
    if args.smoke_test:
        temporary.cleanup()
    return result


if __name__ == "__main__":
    raise SystemExit(main())
