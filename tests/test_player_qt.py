"""Offscreen Qt integration checks; skip explicitly when Qt is unavailable."""
import gc
import importlib.util
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
import weakref

from test_manifest import SAMPLE

HAS_QT = importlib.util.find_spec("PySide6") is not None
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if HAS_QT:
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QImage, QPainter
    from PySide6.QtWidgets import QApplication
    from pet_app.desktop.animation_player import AnimationPlayer


@unittest.skipUnless(HAS_QT, "PySide6 is not installed; Qt integration not verified")
class PlayerQtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def render(self, player, state="idle", now=0, direction=1, size=180):
        image = QImage(size, size, QImage.Format.Format_RGBA8888)
        image.fill(Qt.GlobalColor.transparent)
        painter = QPainter(image)
        try:
            player.paint(painter, size, state, now, direction)
        finally:
            painter.end()
        return image

    def test_decode_cache_and_no_disk_access_during_playback(self):
        player = AnimationPlayer()
        self.assertTrue(player.load(SAMPLE), player.last_error)
        self.assertEqual(player.cached_frame_count, 37)
        with patch("pathlib.Path.open", side_effect=AssertionError("disk read during playback")):
            first = self.render(player)
            later = self.render(player, now=.25)
            self.assertNotEqual(first, later)
            self.render(player, "walk", 1)
            self.render(player, "sleep", 2)
        self.assertEqual(player.cached_frame_count, 37)

    def test_drag_fallback_resets_on_release_and_direction_keeps_timeline(self):
        player = AnimationPlayer()
        self.assertTrue(player.load(SAMPLE))
        idle = self.render(player, "idle", 0)
        self.assertEqual(self.render(player, "drag", 10), idle)
        self.render(player, "drag", 10.25)
        self.assertEqual(self.render(player, "idle", 11), idle)
        self.render(player, "idle", 11.25, -1)
        self.assertEqual(player.timeline.started, 11)

    def test_horizontal_flip_and_anchor(self):
        player = AnimationPlayer()
        self.assertTrue(player.load(SAMPLE))
        right = self.render(player)
        left = self.render(player, direction=-1)
        self.assertTrue(all(left.pixel(x, y) == right.pixel(right.width() - 1 - x, y)
                            for y in range(right.height()) for x in range(right.width())))
        for size in (120, 180, 240):
            rendered = self.render(player, size=size)
            self.assertFalse(rendered.isNull())
            self.assertAlmostEqual(player.geometry(size).anchor_y, size * 154 / 180)

    def test_bad_load_preserves_set_and_successful_swap_releases_old_cache(self):
        player = AnimationPlayer()
        self.assertTrue(player.load(SAMPLE))
        manifest = player.manifest
        old_frame = weakref.ref(next(iter(player._frames.values())))
        with tempfile.TemporaryDirectory() as directory:
            self.assertFalse(player.load(directory))
        self.assertIs(player.manifest, manifest)
        self.assertIsNotNone(old_frame())
        self.assertTrue(player.load(SAMPLE))
        gc.collect()
        self.assertIsNone(old_frame())
        player.clear()
        self.assertFalse(player.using_png)
        self.assertEqual(player.cached_frame_count, 0)

    def test_corrupt_png_payload_rejected_and_code_fallback_renders(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "pet"
            shutil.copytree(SAMPLE, root)
            path = root / "animations/walk/000.png"
            path.write_bytes(path.read_bytes()[:33])  # Valid IHDR; missing pixel payload.
            player = AnimationPlayer()
            self.assertFalse(player.load(root))
            self.assertFalse(player.using_png)
            self.assertIn("decode", player.last_error)
            image = self.render(player)
            self.assertTrue(any(image.pixelColor(x, 100).alpha() for x in range(180)))

