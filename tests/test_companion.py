import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from pet_app.domain.animation import frame_index
from pet_app.domain.hamster_actions import ActionController
from pet_app.packages.companion import load_companion
from pet_app.packages.manifest import ManifestError, load_manifest
from tools.build_hamster_fixture import build_fixture


class CompanionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = build_fixture(Path(self.temp.name) / "fixture")
        self.path = self.root / "companion.json"
        self.data = json.loads(self.path.read_text())

    def write(self, data):
        self.path.write_text(json.dumps(data), encoding="utf-8")

    def test_valid_contract_and_bounded_loop_then_idle(self):
        companion = load_companion(self.root)
        self.assertEqual(set(companion.clips), {"wheel_run"})
        self.assertEqual(dict(companion.durations), {"wheel_run": 6.})
        animation = companion.clips["wheel_run"].animations["idle"]
        self.assertEqual([p.name for p in animation.frames], [f"{i:03}.png" for i in range(4)])
        self.assertEqual([frame_index(animation, t) for t in (0, .125, .25, .375, .5)], [0, 1, 2, 3, 0])
        controller = ActionController(companion.durations)
        self.assertTrue(controller.request("wheel_run"))
        controller.advance(6)
        self.assertEqual(controller.state, "idle")
        with self.assertRaises(TypeError):
            companion.clips["tiny_kiss"] = companion.base

    def test_schema_species_version_and_paths_reject_unsafe_data(self):
        changes = [{"species": "cat"}, {"companion_version": True}, {"companion_version": 2},
                   {"base": "../outside"}, {"base": "/outside"}, {"base": 1},
                   {"actions": {"unknown": "actions/wheel_run"}},
                   {"actions": {"wheel_run": "base"}}, {"actions": []}, {"extra": 1}]
        for change in changes:
            with self.subTest(change=change), self.assertRaises(ManifestError):
                data = copy.deepcopy(self.data)
                data.update(change)
                self.write(data)
                load_companion(self.root)
        self.path.write_text('{"species":"hamster","species":"hamster"}')
        with self.assertRaises(ManifestError):
            load_companion(self.root)

    def test_no_companion_does_not_infer_capability_from_pet_id(self):
        base = load_manifest(self.root / "base")
        self.assertNotIn("wheel_run", base.animations)
        with self.assertRaises(ManifestError):
            load_companion(self.root / "base")
        self.write({**self.data, "actions": {}})
        self.assertEqual(dict(load_companion(self.root).durations), {})

    def test_missing_png_wrong_loop_geometry_and_frame_budget(self):
        path = self.root / "actions/wheel_run/manifest.json"
        data = json.loads(path.read_text())
        for key, value in (("loop", False), ("anchor", [1, 1]),
                           ("size", [100, 100]), ("frames", []),
                           ("frames", ["000.png"]*301), ("fps", 31)):
            altered = copy.deepcopy(data)
            altered["animations"]["idle"][key] = value
            path.write_text(json.dumps(altered))
            with self.subTest(key=key, value=str(value)[:40]), self.assertRaises(ManifestError):
                load_companion(self.root)
        path.write_text(json.dumps(data))
        (path.parent / "000.png").unlink()
        with self.assertRaises(ManifestError):
            load_companion(self.root)

    def test_combined_budgets_and_metadata_limit(self):
        for name in ("MAX_FILES", "MAX_TOTAL_BYTES", "MAX_DECODED_BYTES"):
            with self.subTest(limit=name), patch("pet_app.packages.companion."+name, 1):
                with self.assertRaises(ManifestError):
                    load_companion(self.root)
        with patch("pet_app.packages.companion.MAX_MANIFEST_BYTES", 5):
            with self.assertRaises(ManifestError):
                load_companion(self.root)

    def test_fixture_refuses_overwrite(self):
        before = self.path.read_bytes()
        with self.assertRaises(FileExistsError):
            build_fixture(self.root)
        self.assertEqual(before, self.path.read_bytes())

    def test_one_shot_duration_uses_actual_clip(self):
        self.write({**self.data, "actions": {"tiny_kiss": "actions/wheel_run"}})
        path = self.root / "actions/wheel_run/manifest.json"
        data = json.loads(path.read_text())
        data["animations"]["idle"]["loop"] = False
        path.write_text(json.dumps(data))
        self.assertEqual(load_companion(self.root).durations["tiny_kiss"], .5)

    def test_drink_three_complete_passes_and_interruptions(self):
        self.write({**self.data, "actions": {"drink_break": "actions/wheel_run"}})
        companion = load_companion(self.root)
        animation = companion.clips["drink_break"].animations["idle"]
        controller = ActionController(companion.durations)
        self.assertEqual(companion.durations["drink_break"], 1.5)
        controller.request("drink_break")
        frames = []
        for _ in range(12):
            frames.append(frame_index(animation, controller.elapsed))
            controller.advance(.125)
        self.assertEqual(frames, list(range(4)) * 3)
        self.assertEqual(controller.state, "idle")
        controller.request("drink_break")
        controller.advance(.5)
        controller.request("drink_break")
        self.assertEqual(controller.elapsed, .5)
        controller.set_dragging(True)
        self.assertEqual(controller.state, "drag")
        controller.set_dragging(False)
        self.assertEqual(controller.state, "idle")
        controller.request("drink_break")
        controller.cancel()
        self.assertEqual(controller.state, "idle")
        path = self.root / "actions/wheel_run/manifest.json"
        data = json.loads(path.read_text())
        data["animations"]["idle"]["loop"] = False
        path.write_text(json.dumps(data))
        with self.assertRaises(ManifestError):
            load_companion(self.root)

    def test_optional_keyboard_requires_both_looping_clips_with_shared_budget(self):
        from tools.build_keyboard_fixture import build_keyboard_fixture
        root = build_keyboard_fixture(Path(self.temp.name) / "keyboard")
        companion = load_companion(root)
        self.assertEqual(set(companion.keyboard), {"idle", "type"})
        self.assertEqual(set(companion.clips), {"wheel_run"})
        config = json.loads((root / "companion.json").read_text())
        for keyboard in ({"idle": "keyboard/idle"}, {"idle": "base", "type": "keyboard/type"},
                         {"idle": "../outside", "type": "keyboard/type"}):
            (root / "companion.json").write_text(json.dumps({**config, "keyboard": keyboard}))
            with self.assertRaises(ManifestError):
                load_companion(root)
        (root / "companion.json").write_text(json.dumps(config))
        with patch("pet_app.packages.companion.MAX_FILES", 1), self.assertRaises(ManifestError):
            load_companion(root)
        path = root / "keyboard/type/manifest.json"
        data = json.loads(path.read_text())
        data["animations"]["idle"]["loop"] = False
        path.write_text(json.dumps(data))
        with self.assertRaises(ManifestError):
            load_companion(root)

    def test_drink_preview_export_preserves_source_and_refuses_overwrite(self):
        from tools.prepare_h2_drink_preview import prepare
        self.write({**self.data, "actions": {"drink_break": "actions/wheel_run"}})
        path = self.root / "actions/wheel_run/manifest.json"
        data = json.loads(path.read_text())
        data["animations"]["idle"]["loop"] = False
        path.write_text(json.dumps(data))
        before = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        output = self.root.parent / "preview"
        prepare(self.root, output)
        self.assertEqual(load_companion(output).durations["drink_break"], 1.5)
        for relative, content in before.items():
            self.assertEqual((self.root / relative).read_bytes(), content)
            if relative != path.relative_to(self.root):
                self.assertEqual((output / relative).read_bytes(), content)
        with self.assertRaises(FileExistsError):
            prepare(self.root, output)

    @unittest.skipUnless(importlib.util.find_spec("PySide6"), "Qt decoder unavailable")
    def test_fixture_full_png_decode_alpha_and_corrupt_payload(self):
        from pet_app.packages.images import validate_images, prepare_pet
        companion = load_companion(self.root)
        for manifest in (companion.base, *companion.clips.values()):
            validate_images(manifest)
        images = prepare_pet(companion.clips["wheel_run"].root).images
        for image in images.values():
            self.assertTrue(image.hasAlphaChannel())
            self.assertEqual(image.pixelColor(0, 0).alpha(), 0)
            self.assertGreater(image.pixelColor(90, 90).alpha(), 0)
        self.assertGreater(len({bytes(im.constBits()) for im in images.values()}), 1)
        broken = next(iter(images))
        broken.write_bytes(broken.read_bytes()[:33])  # Valid IHDR, broken PNG payload.
        with self.assertRaises(ManifestError):
            validate_images(load_companion(self.root).clips["wheel_run"])
