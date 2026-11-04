import copy
import json
from pathlib import Path
import shutil
import struct
import tempfile
import unittest
from unittest.mock import patch
import zlib

from pet_app.packages.manifest import ManifestError, load_manifest

SAMPLE = Path(__file__).resolve().parents[1] / "src/pet_app/assets/sample-cat"


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name) / "pet"
        shutil.copytree(SAMPLE, self.root)
        self.data = json.loads((self.root / "manifest.json").read_text(encoding="utf-8"))

    def write(self, data=None):
        (self.root / "manifest.json").write_text(json.dumps(data if data is not None else self.data), encoding="utf-8")

    def test_sample_and_order_and_immutable_metadata(self):
        frames = self.data["animations"]["idle"]["frames"]
        frames.reverse()
        self.write()
        manifest = load_manifest(self.root)
        self.assertEqual(manifest.pet_id, "sample-cat")
        self.assertEqual(manifest.animations["idle"].frames[0].name, "011.png")
        self.assertEqual(len(manifest.animations["walk"].frames), 12)
        with self.assertRaises(TypeError):
            manifest.animations["walk"] = manifest.animations["idle"]

    def test_optional_actions_use_idle_including_drag(self):
        self.data["animations"] = {"idle": self.data["animations"]["idle"]}
        self.write()
        manifest = load_manifest(self.root)
        for state in ("walk", "sleep", "drag"):
            self.assertIs(manifest.animation_for(state), manifest.animations["idle"])

    def test_missing_and_unknown_fields(self):
        for key in self.data:
            data = copy.deepcopy(self.data)
            del data[key]
            self.write(data)
            with self.subTest(missing=key), self.assertRaisesRegex(ManifestError, "missing"):
                load_manifest(self.root)
        self.write({**self.data, "execute": "script.py"})
        with self.assertRaisesRegex(ManifestError, "unknown"):
            load_manifest(self.root)

    def test_bad_top_level_values(self):
        for field, values in {
            "format_version": [True, "1", 2, 1.0],
            "id": ["", "../cat", "mèo", 123, "x" * 65],
            "name": [" ", None, "x" * 101],
            "animations": [[], {}, {"walk": {}}],
        }.items():
            for value in values:
                self.write({**self.data, field: value})
                with self.subTest(field=field, value=value), self.assertRaises(ManifestError):
                    load_manifest(self.root)

    def test_bad_animation_values(self):
        for field, values in {
            "fps": [0, 31, True, "12", 1.5],
            "loop": [1, "true", None],
            "size": [[0, 180], [1025, 180], [180], [True, 180]],
            "anchor": [[180, 154], [-1, 154], [90, True]],
            "frames": [[], "000.png", [None], ["animations/idle/000.png"] * 301],
        }.items():
            for value in values:
                data = copy.deepcopy(self.data)
                data["animations"]["idle"][field] = value
                self.write(data)
                with self.subTest(field=field, value=str(value)[:40]), self.assertRaises(ManifestError):
                    load_manifest(self.root)

    def test_anchor_mismatch(self):
        self.data["animations"]["sleep"]["anchor"] = [89, 154]
        self.write()
        with self.assertRaisesRegex(ManifestError, "share size and anchor"):
            load_manifest(self.root)

    def test_wrong_frame_dimensions(self):
        self.data["animations"]["idle"]["size"] = [181, 180]
        self.write()
        with self.assertRaisesRegex(ManifestError, "dimensions"):
            load_manifest(self.root)

    def test_unsafe_paths_and_missing_file(self):
        for value in ("../outside.png", "/outside.png", "C:/a.png", "a\\b.png", "//host/a.png",
                      "a//b.png", "a/./b.png", "a/../b.png", "a/\x00b.png", "missing.png"):
            self.write({**self.data, "preview": value})
            with self.subTest(path=value), self.assertRaises(ManifestError):
                load_manifest(self.root)

    def test_duplicate_json_keys_and_constants_and_malformed_json(self):
        for raw in ('{"id":"a","id":"b"}', '{"id":NaN}', '{"id":Infinity}', '[1]', '{'):
            (self.root / "manifest.json").write_text(raw, encoding="utf-8")
            with self.subTest(raw=raw), self.assertRaises(ManifestError):
                load_manifest(self.root)

    def test_manifest_file_and_cache_budgets(self):
        for constant, limit in (("MAX_MANIFEST_BYTES", 10), ("MAX_FILE_BYTES", 10),
                                ("MAX_TOTAL_BYTES", 10), ("MAX_DECODED_BYTES", 10), ("MAX_FILES", 1)):
            with self.subTest(constant=constant), patch(f"pet_app.packages.manifest.{constant}", limit):
                with self.assertRaises(ManifestError):
                    load_manifest(self.root)

    def test_invalid_png_and_missing_alpha(self):
        preview = self.root / "preview.png"
        original = preview.read_bytes()
        preview.write_bytes(b"not a PNG")
        with self.assertRaisesRegex(ManifestError, "PNG header"):
            load_manifest(self.root)
        header = bytearray(original)
        header[25] = 2  # RGB, no alpha; update CRC so rejection is about format.
        header[29:33] = struct.pack(">I", zlib.crc32(header[12:29]))
        preview.write_bytes(header)
        with self.assertRaisesRegex(ManifestError, "alpha"):
            load_manifest(self.root)

    def test_symlink_rejected_when_supported(self):
        path = self.root / "link.png"
        try:
            path.symlink_to(self.root / "preview.png")
        except OSError:
            self.skipTest("Host does not allow creating symlinks")
        self.write({**self.data, "preview": "link.png"})
        with self.assertRaisesRegex(ManifestError, "Symlink/junction"):
            load_manifest(self.root)
