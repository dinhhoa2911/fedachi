"""Generate original, temporary cat PNGs using Python's standard library only.

No third-party artwork or paid service. Re-run from any working directory.
"""
import json
import math
from pathlib import Path
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1] / "src/pet_app/assets/sample-cat"
SIZE = 180
INK = (88, 61, 50, 255)
FUR = (233, 183, 121, 255)
PINK = (182, 111, 107, 255)


class Canvas:
    def __init__(self):
        self.pixels = bytearray(SIZE * SIZE * 4)

    def dot(self, x, y, color):
        if 0 <= x < SIZE and 0 <= y < SIZE:
            index = (y * SIZE + x) * 4
            self.pixels[index:index + 4] = bytes(color)

    def ellipse(self, box, color):
        left, top, right, bottom = box
        rx, ry = (right - left) / 2, (bottom - top) / 2
        cx, cy = left + rx, top + ry
        for y in range(max(0, int(top)), min(SIZE, math.ceil(bottom))):
            for x in range(max(0, int(left)), min(SIZE, math.ceil(right))):
                if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1:
                    self.dot(x, y, color)

    def outlined_ellipse(self, box):
        self.ellipse(box, INK)
        l, t, r, b = box
        self.ellipse((l + 3, t + 3, r - 3, b - 3), FUR)

    def triangle(self, points, color):
        def cross(a, b, x, y):
            return (x - a[0]) * (b[1] - a[1]) - (y - a[1]) * (b[0] - a[0])
        for y in range(max(0, int(min(p[1] for p in points))), min(SIZE, math.ceil(max(p[1] for p in points)))):
            for x in range(max(0, int(min(p[0] for p in points))), min(SIZE, math.ceil(max(p[0] for p in points)))):
                sides = [cross(points[i], points[(i + 1) % 3], x + .5, y + .5) for i in range(3)]
                if min(sides) >= 0 or max(sides) <= 0:
                    self.dot(x, y, color)

    def line(self, a, b, color=INK):
        steps = max(abs(int(b[0] - a[0])), abs(int(b[1] - a[1])), 1)
        for step in range(steps + 1):
            x = a[0] + (b[0] - a[0]) * step / steps
            y = a[1] + (b[1] - a[1]) * step / steps
            self.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), color)

    def save(self, path):
        def chunk(kind, data):
            return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
        rows = b"".join(b"\0" + self.pixels[y * SIZE * 4:(y + 1) * SIZE * 4] for y in range(SIZE))
        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 6, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(png)


def render(state, index, count):
    image = Canvas()
    phase = 2 * math.pi * index / count
    bob = round(math.sin(phase) * 2)
    image.outlined_ellipse((127, 83 + bob, 151, 140 + bob))
    image.outlined_ellipse((44, 82 + bob, 139, 147))
    for x, offset in ((57, 0), (106, math.pi)):
        step = round(math.sin(phase + offset) * 5) if state == "walk" else 0
        image.outlined_ellipse((x + step, 128, x + step + 24, 154))
    dy = bob + (12 if state == "sleep" else 0)
    for triangle in (((40, 68 + dy), (43, 28 + dy), (74, 48 + dy)),
                     ((97, 48 + dy), (128, 28 + dy), (134, 76 + dy))):
        image.triangle(triangle, INK)
    image.triangle(((46, 55 + dy), (47, 36 + dy), (66, 49 + dy)), PINK)
    image.triangle(((105, 49 + dy), (124, 36 + dy), (128, 60 + dy)), PINK)
    image.outlined_ellipse((34, 43 + dy, 140, 122 + dy))
    for x in (62, 108):
        if state == "sleep" or (state == "idle" and index == count - 2):
            image.line((x - 5, 78 + dy), (x + 5, 78 + dy))
        else:
            image.ellipse((x - 3, 74 + dy, x + 3, 82 + dy), INK)
    image.ellipse((80, 85 + dy, 92, 93 + dy), PINK)
    image.line((86, 94 + dy), (80, 100 + dy))
    image.line((86, 94 + dy), (92, 100 + dy))
    if state == "sleep":
        image.line((143, 40 + bob), (153, 40 + bob))
        image.line((153, 40 + bob), (143, 50 + bob))
        image.line((143, 50 + bob), (153, 50 + bob))
    return image


def main():
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    total = 0
    for state, animation in manifest["animations"].items():
        for index, frame in enumerate(animation["frames"]):
            image = render(state, index, len(animation["frames"]))
            image.save(ROOT / frame)
            total += 1
            if state == "idle" and index == 0:
                image.save(ROOT / manifest["preview"])
    print(f"Generated {total} RGBA PNG frames + preview at {ROOT}")


if __name__ == "__main__":
    main()
