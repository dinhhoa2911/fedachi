"""Keyboard activity only: no keys, text, window identity, Qt or OS access."""
import math

STOP_DELAY = .2


class KeyboardBuddy:
    def __init__(self):
        self.enabled = False
        self.reset()

    def reset(self):
        self.state = "keyboard_idle"
        self.elapsed = 0.
        self.quiet = STOP_DELAY
        self.speed = 1.

    def set_enabled(self, enabled):
        self.enabled = bool(enabled)
        self.reset()

    def advance(self, seconds, count=0):
        if (isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or
                not math.isfinite(seconds) or seconds < 0 or
                type(count) is not int or not 0 <= count <= 4096):
            raise ValueError("Expected active delta and bounded activity count")
        if not self.enabled:
            return None
        self.quiet = 0. if count else self.quiet + seconds
        state = "keyboard_type" if self.quiet < STOP_DELAY else "keyboard_idle"
        changed = state != self.state
        if changed:
            self.state, self.elapsed = state, 0.
            if state == "keyboard_idle":
                self.speed = 1.
        else:
            self.elapsed += seconds * self.speed
        if count:
            self.speed = min(1.5, 1. + count / 40.)
        return ("typing_started" if changed and count else
                "typing_stopped" if changed else "typing_active" if count else None)
