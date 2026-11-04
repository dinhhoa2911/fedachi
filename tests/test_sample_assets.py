"""Check generated PNG payloads with the standard library, without Qt/Pillow."""
import struct
import unittest
import zlib

from test_manifest import SAMPLE
from pet_app.packages.manifest import load_manifest


def decode_generated_png(path):
    raw = path.read_bytes()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n", "PNG signature"
    position, payload, dimensions, ended = 8, bytearray(), None, False
    while position < len(raw):
        length = struct.unpack(">I", raw[position:position + 4])[0]
        kind = raw[position + 4:position + 8]
        data = raw[position + 8:position + 8 + length]
        crc = struct.unpack(">I", raw[position + 8 + length:position + 12 + length])[0]
        assert zlib.crc32(kind + data) == crc, "chunk checksum"
        if kind == b"IHDR":
            width, height, depth, color, compression, filtering, interlace = struct.unpack(">IIBBBBB", data)
            assert (depth, color, compression, filtering, interlace) == (8, 6, 0, 0, 0)
            dimensions = width, height
        elif kind == b"IDAT":
            payload.extend(data)
        elif kind == b"IEND":
            ended = True
        position += length + 12
    assert ended and dimensions, "complete PNG"
    rows = zlib.decompress(payload)
    width, height = dimensions
    stride = width * 4 + 1
    assert len(rows) == stride * height, "decoded size"
    assert all(rows[y * stride] == 0 for y in range(height)), "generator uses filter 0"
    return dimensions, b"".join(rows[y * stride + 1:(y + 1) * stride] for y in range(height))


class SampleAssetTests(unittest.TestCase):
    def test_all_generated_frames_have_alpha_stable_ground_and_motion(self):
        manifest = load_manifest(SAMPLE)
        for state, animation in manifest.animations.items():
            distinct = set()
            for frame in animation.frames:
                with self.subTest(state=state, frame=frame.name):
                    size, pixels = decode_generated_png(frame)
                    self.assertEqual(size, (180, 180))
                    alpha = pixels[3::4]
                    self.assertEqual((min(alpha), max(alpha)), (0, 255))
                    bottom = max(index // 180 for index, value in enumerate(alpha) if value)
                    self.assertEqual(bottom + 1, animation.anchor[1])
                    distinct.add(pixels)
            self.assertEqual(len(animation.frames), 12)
            self.assertGreater(len(distinct), 1)
        self.assertEqual(decode_generated_png(manifest.preview), decode_generated_png(manifest.animations["idle"].frames[0]))
