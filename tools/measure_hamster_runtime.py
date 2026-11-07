"""Compare bounded manual/automatic sessions using one local companion and temp data."""
import argparse
import json
from pathlib import Path
import random
import tempfile

from PySide6.QtCore import QEventLoop, QTimer
from PySide6.QtWidgets import QApplication

from pet_app.domain.hamster_scheduler import HamsterScheduler
from pet_app.settings import Settings
from tools.measure_runtime import Probe, observe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--companion-dir", type=Path, required=True)
    parser.add_argument("--seconds", type=float, default=20)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not 15 <= args.seconds <= 60:
        parser.error("seconds must be 15..60 per mode")
    app = QApplication([])
    app.setQuitOnLastWindowClosed(False)
    report = {"qpa": app.platformName(), "seconds_per_mode": args.seconds,
              "note": "Short observation, same preloaded image set; not a long-term leak test.",
              "conditions": {}}
    with tempfile.TemporaryDirectory() as directory:
        window = Probe(Settings(automatic=False), Path(directory) / "settings.json")
        window.show()
        window.load_companion(args.companion_dir)
        loop, poll, deadline = QEventLoop(), QTimer(), QTimer()
        poll.timeout.connect(lambda: loop.quit() if not window.library_ui().busy else None)
        deadline.setSingleShot(True)
        deadline.timeout.connect(loop.quit)
        poll.start(5)
        deadline.start(10000)
        loop.exec()
        poll.stop()
        deadline.stop()
        if window.companion is None:
            raise RuntimeError("Companion did not load")
        actions = list(window.companion.players)
        index = 0

        def manual_next():
            nonlocal index
            if window.companion.controller.active is None:
                window.play_companion_action(actions[index % len(actions)])
                index += 1

        manual = QTimer()
        manual.timeout.connect(manual_next)
        manual_next()
        manual.start(1000)
        report["conditions"]["manual"] = observe(window, args.seconds)
        manual.stop()
        window.set_state("idle")
        window.companion.scheduler = HamsterScheduler(random.Random(7))
        window.set_automatic(True)
        report["conditions"]["automatic"] = observe(window, args.seconds)
        window.timer.stop()
        window.screen_timer.stop()
        window.tray_watchdog.stop()
        window._unregister_session_notifications()
        window.tray.hide()
        app.aboutToQuit.disconnect(window.save_settings)
        window._clear_companion()
        window.player.clear()
        window.hide()
        window.deleteLater()
        app.processEvents()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Recorded", args.output)
    for mode, result in report["conditions"].items():
        print(mode, "CPU one core %:", result["cpu_one_core_percent"],
              "memory start/end:", result["memory"][0], result["memory"][-1])


if __name__ == "__main__":
    main()
