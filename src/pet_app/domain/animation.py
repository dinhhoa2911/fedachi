"""Frame timing and anchor geometry; no GUI or filesystem access."""
from dataclasses import dataclass
import math

from pet_app.packages.manifest import Animation, Manifest


def frame_index(animation: Animation, elapsed: float) -> int:
    tick = math.floor(max(0.0, elapsed) * animation.fps)
    count = len(animation.frames)
    return tick % count if animation.loop else min(tick, count - 1)


@dataclass(frozen=True)
class Layout:
    scale: float
    anchor_x: float
    anchor_y: float


def layout(window_size: int, canvas: tuple[int, int], anchor: tuple[int, int]) -> Layout:
    scale = min(window_size / canvas[0], window_size / canvas[1])
    return Layout(scale, (window_size - canvas[0] * scale) / 2 + anchor[0] * scale,
                  (window_size - canvas[1] * scale) / 2 + anchor[1] * scale)


class Timeline:
    def __init__(self, manifest: Manifest):
        self.manifest = manifest
        self.state = None
        self.started = 0.0

    def select(self, state: str, now: float) -> tuple[Animation, int]:
        if state != self.state:
            self.state, self.started = state, now
        animation = self.manifest.animation_for(state)
        return animation, frame_index(animation, now - self.started)
