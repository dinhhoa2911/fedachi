"""Manual action lifecycle only; no Qt, hook, movement or automatic scheduler."""
from dataclasses import dataclass
from enum import IntEnum
import math
from types import MappingProxyType


@dataclass(frozen=True)
class ActionSpec:
    loop: bool
    seconds: float | None  # None means clip duration multiplied by passes.
    passes: int = 1


ACTIONS = MappingProxyType({
    "wheel_run": ActionSpec(True, 6.0),
    "drink_break": ActionSpec(True, None, 3),
    "nap_time": ActionSpec(True, 8.0),
    "pancake_pose": ActionSpec(True, 5.0),
    "tiny_kiss": ActionSpec(False, None),
    "desk_supervisor": ActionSpec(True, 6.0),
})


class Priority(IntEnum):
    AUTOMATIC = 0
    KEYBOARD = 1
    MANUAL = 2


class ActionController:
    def __init__(self, durations=None):
        durations = dict(durations or {})
        if any(name not in ACTIONS or isinstance(value, bool) or
               not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0
               for name, value in durations.items()):
            raise ValueError("Invalid action or duration")
        self.available = MappingProxyType(durations)
        self.active = None
        self.priority = None
        self.elapsed = 0.0
        self._suspended = set()
        self.dragging = False

    @property
    def state(self):
        return "drag" if self.dragging else self.active or "idle"

    def request(self, action, priority=Priority.MANUAL):
        priority = Priority(priority)
        if self.dragging or self._suspended or action not in self.available:
            return False
        if self.priority is not None and priority < self.priority:
            return False
        if self.active == action:
            self.priority = priority
            return True  # Same event cannot restart the clip.
        self.active, self.priority, self.elapsed = action, priority, 0.0
        return True

    def advance(self, seconds):
        if (isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or
                not math.isfinite(seconds) or seconds < 0):
            raise ValueError("Expected finite nonnegative active delta")
        if self.active is None or self.dragging or self._suspended:
            return
        self.elapsed += seconds
        if self.elapsed >= self.available[self.active]:
            self.cancel()

    def suspend(self, reason, enabled=True):
        if reason not in {"pause", "hidden", "lock", "sleep"}:
            raise ValueError("Unknown suspension reason")
        if enabled:
            self._suspended.add(reason)
        else:
            self._suspended.discard(reason)

    def set_dragging(self, enabled):
        if self.dragging == bool(enabled):
            return
        self.cancel()
        self.dragging = bool(enabled)

    def cancel(self):
        self.active, self.priority, self.elapsed = None, None, 0.0
