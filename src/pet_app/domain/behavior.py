"""UI-independent behavior, driven by elapsed seconds."""
from enum import StrEnum
import random


class State(StrEnum):
    IDLE = "idle"
    WALK = "walk"
    SLEEP = "sleep"
    DRAG = "drag"


class Behavior:
    def __init__(self, rng=None):
        self.rng = rng or random.Random()
        self.state = State.IDLE
        self.remaining = 5.0
        self.automatic = True
        self.direction = 1

    def set_state(self, state):
        self.state = State(state)
        self.remaining = self.rng.uniform(4, 9)

    def tick(self, seconds):
        if not self.automatic or self.state == State.DRAG:
            return
        self.remaining -= max(0, seconds)
        if self.remaining <= 0:
            choices = [s for s in (State.IDLE, State.WALK, State.SLEEP) if s != self.state]
            self.set_state(self.rng.choice(choices))
            if self.state == State.WALK:
                self.direction = self.rng.choice((-1, 1))
