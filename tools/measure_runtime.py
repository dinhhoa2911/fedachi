"""Bounded, isolated Qt runtime probe. Never use the personal library/settings."""
import argparse
import ctypes
from ctypes import wintypes
import gc
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import weakref

from PySide6 import __version__ as qt_version
from PySide6.QtCore import QEventLoop, QTimer
from PySide6.QtWidgets import QApplication
from pet_app.desktop.window import PetWindow, SAMPLE_PET
from pet_app.domain.behavior import State
from pet_app.settings import Settings


class Counters(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + [
        (name, ctypes.c_size_t) for name in ("PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage",
        "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage", "QuotaNonPagedPoolUsage", "PagefileUsage",
        "PeakPagefileUsage", "PrivateUsage")]


if sys.platform == "win32":
    MEMORY_API = ctypes.WinDLL("psapi", use_last_error=True).GetProcessMemoryInfo
    MEMORY_API.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
    MEMORY_API.restype = wintypes.BOOL


def memory():
    if sys.platform != "win32":
        return {"working_set_mib": None, "private_mib": None}
    counters = Counters()
    counters.cb = ctypes.sizeof(counters)
    if not MEMORY_API(wintypes.HANDLE(-1), ctypes.byref(counters), counters.cb):
        raise ctypes.WinError(ctypes.get_last_error())
    return {"working_set_mib": round(counters.WorkingSetSize / 2**20, 3),
            "private_mib": round(counters.PrivateUsage / 2**20, 3)}


class Probe(PetWindow):
    def __init__(self, *args, **kwargs):
        self.paint_count = self.tick_count = 0
        super().__init__(*args, **kwargs)

    def paintEvent(self, event):
        self.paint_count += 1
        super().paintEvent(event)

    def tick(self):
        self.tick_count += 1
        super().tick()


def observe(window, seconds):
    loop, deadline, sampler = QEventLoop(), QTimer(), QTimer()
    samples = [memory()]
    deadline.setSingleShot(True)
    deadline.timeout.connect(loop.quit)
    sampler.timeout.connect(lambda: samples.append(memory()))
    sampler.start(1000)
    deadline.start(round(seconds * 1000))
    wall, cpu = time.monotonic(), time.process_time()
    paints, ticks = window.paint_count, window.tick_count
    loop.exec()
    duration, consumed = time.monotonic() - wall, time.process_time() - cpu
    deadline.stop()
    sampler.stop()
    samples.append(memory())
    return {"seconds": round(duration, 3), "cpu_one_core_percent": round(100 * consumed / duration, 3),
            "paints": window.paint_count - paints, "ticks": window.tick_count - ticks, "memory": samples}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=5)
    parser.add_argument("--long-seconds", type=float, default=0)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not 1 <= args.seconds <= 60 or not 0 <= args.long_seconds <= 600:
        parser.error("seconds 1..60; long-seconds 0..600")
    app = QApplication([])
    app.setQuitOnLastWindowClosed(False)
    report = {"platform": sys.platform, "qt": qt_version, "qpa": app.platformName(),
              "pet": "bundled sample, 180px, 37 cached PNGs", "cpu_units": "100% = one logical CPU",
              "probe_version": 2,
              "conditions": {}, "swap_samples": []}
    with tempfile.TemporaryDirectory() as directory:
        window = Probe(Settings(), Path(directory) / "settings.json")
        window.behavior.automatic = False
        window.show()
        app.processEvents()
        for name, state in (("idle", State.IDLE), ("walk", State.WALK)):
            window.behavior.set_state(state)
            report["conditions"][name] = observe(window, args.seconds)
        if hasattr(window, "set_paused"):
            window.set_paused(True)
            report["conditions"]["paused"] = observe(window, args.seconds)
            window.set_paused(False)
        # No real tray in offscreen: use QWidget.hide for baseline. M3's explicit
        # hide path is verified separately with controlled tray availability.
        if hasattr(window, "clock"):
            window.clock.set_hidden(True, time.monotonic())
            window._sync_updates()
        window.hide()
        report["conditions"]["hidden"] = observe(window, args.seconds)
        if hasattr(window, "clock"):
            window.clock.set_hidden(False, time.monotonic())
            window._sync_updates()
        window.show()
        window.behavior.set_state(State.IDLE)
        if args.long_seconds:
            report["conditions"]["long_idle"] = observe(window, args.long_seconds)
        old = []
        for index in range(31):
            if index:
                old.append(weakref.ref(next(iter(window.player._frames.values()))))
            assert window.player.load(SAMPLE_PET), window.player.last_error
            if index % 5 == 0:
                gc.collect()
                report["swap_samples"].append({"cycle": index, "live_old_wrappers": sum(ref() is not None for ref in old),
                                                **memory()})
        window.timer.stop()
        window.tray.hide()
        window.player.clear()
        window.hide()
        app.aboutToQuit.disconnect(window.save_settings)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Recorded", args.output)
    for name, result in report["conditions"].items():
        print(name, "CPU", result["cpu_one_core_percent"], "ticks", result["ticks"], "paints", result["paints"])


if __name__ == "__main__":
    main()
