"""Session-only playback clock. No Qt or persistent settings."""


class SessionClock:
    def __init__(self, now):
        self.last = now
        self.elapsed = 0.0
        self.paused = False
        self.hidden = False
        self.suspended = False

    @property
    def running(self):
        return not (self.paused or self.hidden or self.suspended)

    def advance(self, now):
        gap = max(0.0, now - self.last)
        self.last = now
        # Long event-loop gaps are treated like sleep: discard, never catch up.
        dt = min(gap, .1) if self.running and gap <= 2.0 else 0.0
        self.elapsed += dt
        return dt

    def set_paused(self, value, now):
        self.advance(now)
        self.paused = bool(value)

    def set_hidden(self, value, now):
        self.advance(now)
        self.hidden = bool(value)

    def set_suspended(self, value, now):
        self.advance(now)
        self.suspended = bool(value)
