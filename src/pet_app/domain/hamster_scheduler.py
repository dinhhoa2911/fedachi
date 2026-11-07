"""Weighted companion scheduling on active-session deltas, independent of Qt."""
import math
import random
from types import MappingProxyType
from pet_app.domain.behavior import State

# (weight, cooldown in active seconds since the action starts).
# Kiss is deliberately manual-only.
AUTOMATIC_ACTIONS = MappingProxyType({
    "wheel_run": (3, 30.),
    "drink_break": (2, 45.),
    "nap_time": (1, 90.),
    "pancake_pose": (2, 35.),
    "desk_supervisor": (2, 30.),
})


class HamsterScheduler:
    def __init__(self, rng=None):
        self.rng = rng if rng is not None else random.Random()
        self.elapsed = 0.
        self.last_action = None
        self.cooldowns = {}
        self.last_basic = None
        self.defer()

    def advance(self, seconds):
        if (isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or
                not math.isfinite(seconds) or seconds < 0):
            raise ValueError("Expected finite nonnegative active delta")
        self.elapsed += seconds

    def defer(self):
        """Leave 8–15 active seconds after completion, manual input or enabling."""
        self.next_at = self.elapsed + self.rng.uniform(8., 15.)
        self.basic_next_at = self.next_at

    def begin_break(self):
        self.defer()
        return self.choose_basic(force=True)

    def choose_basic(self, *, force=False):
        """Use the same scheduler for 4–9 second basic states during breaks."""
        if not force and self.elapsed < self.basic_next_at:
            return None
        choices = [state for state in (State.IDLE, State.WALK, State.SLEEP)
                   if state != self.last_basic]
        self.last_basic = self.rng.choice(choices)
        self.basic_next_at = self.elapsed + self.rng.uniform(4., 9.)
        return self.last_basic

    def started(self, action):
        self.last_action = action
        if action in AUTOMATIC_ACTIONS:
            self.cooldowns[action] = self.elapsed + AUTOMATIC_ACTIONS[action][1]
        self.defer()

    def choose(self, available):
        if self.elapsed < self.next_at:
            return None
        supported = [name for name in AUTOMATIC_ACTIONS if name in available]
        candidates = [name for name in supported
                      if self.elapsed >= self.cooldowns.get(name, 0.)
                      and (name != self.last_action or len(supported) == 1)]
        if not candidates:
            return None
        weights = [AUTOMATIC_ACTIONS[name][0] for name in candidates]
        return self.rng.choices(candidates, weights=weights, k=1)[0]
