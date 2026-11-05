"""Work-area placement in Qt logical coordinates; no device-scale multiplication."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Box:
    x: int
    y: int
    width: int
    height: int


def place_window(window: Box, areas: list[Box]) -> Box:
    areas = [area for area in areas if area.width > 0 and area.height > 0]
    if not areas:
        return window  # Screen topology can be temporarily empty during reconnect.
    cx, cy = window.x + window.width / 2, window.y + window.height / 2
    def score(area):
        overlap = (max(0, min(window.x + window.width, area.x + area.width) - max(window.x, area.x)) *
                   max(0, min(window.y + window.height, area.y + area.height) - max(window.y, area.y)))
        dx = max(area.x - cx, 0, cx - area.x - area.width)
        dy = max(area.y - cy, 0, cy - area.y - area.height)
        return overlap, -(dx * dx + dy * dy)
    area = max(areas, key=score)
    factor = min(1, area.width / window.width, area.height / window.height)
    width, height = max(1, int(window.width * factor)), max(1, int(window.height * factor))
    return Box(max(area.x, min(window.x, area.x + area.width - width)),
               max(area.y, min(window.y, area.y + area.height - height)), width, height)
