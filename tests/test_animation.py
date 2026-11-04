from dataclasses import replace
import unittest

from pet_app.domain.animation import Timeline, frame_index, layout
from pet_app.packages.manifest import load_manifest
from test_manifest import SAMPLE


class AnimationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = load_manifest(SAMPLE)

    def test_frame_boundaries_loop_and_long_elapsed(self):
        animation = self.manifest.animations["walk"]
        for elapsed, expected in ((0, 0), (.01, 0), (1 / 12, 1), (.999, 11),
                                  (1, 0), (1.25, 3), (1000.25, 3), (-1, 0)):
            with self.subTest(elapsed=elapsed):
                self.assertEqual(frame_index(animation, elapsed), expected)

    def test_nonloop_holds_last_and_single_frame(self):
        animation = replace(self.manifest.animations["idle"], loop=False)
        self.assertEqual(frame_index(animation, 100), 11)
        self.assertEqual(frame_index(replace(animation, frames=animation.frames[:1]), 100), 0)

    def test_state_resets_timeline_and_drag_falls_back(self):
        timeline = Timeline(self.manifest)
        self.assertEqual(timeline.select("idle", 100)[1], 0)
        self.assertEqual(timeline.select("idle", 100.25)[1], 3)
        self.assertEqual(timeline.select("walk", 101)[1], 0)
        animation, index = timeline.select("drag", 102)
        self.assertIs(animation, self.manifest.animations["idle"])
        self.assertEqual(index, 0)
        self.assertEqual(timeline.select("drag", 102.25)[1], 3)
        self.assertEqual(timeline.select("idle", 103)[1], 0)

    def test_anchor_fit_rectangular_canvas(self):
        geometry = layout(180, (200, 100), (100, 90))
        self.assertEqual(geometry.scale, .9)
        self.assertEqual((geometry.anchor_x, geometry.anchor_y), (90, 126))

    def test_resize_preserves_global_anchor(self):
        for size in (120, 180, 240):
            old, new = layout(180, (180, 180), (90, 154)), layout(size, (180, 180), (90, 154))
            x, y = 100 + old.anchor_x - new.anchor_x, 100 + old.anchor_y - new.anchor_y
            self.assertEqual((x + new.anchor_x, y + new.anchor_y), (190, 254))
