from pathlib import Path
import stat
import struct
import tempfile
import threading
import unittest
from unittest.mock import patch
import zipfile

from pet_app.packages.archive import Cancelled, extract_petpack
from pet_app.packages.manifest import ManifestError


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "test.petpack"
        self.stages = self.root / "stages"

    def write(self, names, compression=zipfile.ZIP_DEFLATED):
        with zipfile.ZipFile(self.source, "w", compression=compression) as archive:
            for name in names:
                archive.writestr(name, b"{}")
        # ZipInfo normalizes the host separator when *writing* on Windows.
        # Restore raw backslashes in both ZIP headers to model hostile input.
        if any("\\" in name for name in names):
            raw = self.source.read_bytes()
            for name in names:
                if "\\" in name:
                    raw = raw.replace(name.replace("\\", "/").encode(), name.encode())
            self.source.write_bytes(raw)

    def assert_rejected(self):
        with self.assertRaises(ManifestError):
            with extract_petpack(self.source, self.stages):
                self.fail("Unsafe archive accepted")
        self.assertEqual(list(self.stages.glob("stage-*")), [])

    def test_valid_stage_and_cleanup_after_success_and_exception(self):
        self.write(["manifest.json", "animations/idle/0.png"])
        with extract_petpack(self.source, self.stages) as stage:
            self.assertEqual((stage / "animations/idle/0.png").read_bytes(), b"{}")
        self.assertFalse(stage.exists())
        with self.assertRaisesRegex(ValueError, "consumer"):
            with extract_petpack(self.source, self.stages):
                raise ValueError("consumer failure")
        self.assertEqual(list(self.stages.iterdir()), [])

    def test_unsafe_windows_names(self):
        for name in ("../escape.png", "/escape.png", "C:/escape.png", "//host/a.png", "a\\b.png",
                     "a/../b.png", "a//b.png", "a/./b.png", "a:stream.png", "CON.png", "LPT1/a.png",
                     "a. /b.png", "trailing./b.png", "a?.png", "a\x00.png", "code.py"):
            with self.subTest(name=name):
                self.write(["manifest.json", name])
                self.assert_rejected()
        self.assertFalse((self.root / "escape.png").exists())

    def test_case_duplicates_and_file_directory_collisions(self):
        for names in (("a.png", "A.png"), ("a.png", "a.png/b.png"),
                      ("A/one.png", "a/two.png"), ("é.png", "e\u0301.png")):
            with self.subTest(names=names):
                self.write(["manifest.json", *names])
                self.assert_rejected()

    def test_symlink_and_special_files(self):
        for mode in (stat.S_IFLNK | 0o777, stat.S_IFIFO | 0o600):
            with zipfile.ZipFile(self.source, "w") as archive:
                archive.writestr("manifest.json", "{}")
                info = zipfile.ZipInfo("link.png")
                info.create_system = 3
                info.external_attr = mode << 16
                archive.writestr(info, "outside")
            self.assert_rejected()

    def test_limits_compression_bad_zip_and_missing_root_manifest(self):
        for constant in ("MAX_ARCHIVE_BYTES", "MAX_ENTRIES", "MAX_MANIFEST_BYTES", "MAX_TOTAL_BYTES"):
            self.write(["manifest.json", "a.png"])
            with self.subTest(limit=constant), patch(f"pet_app.packages.archive.{constant}", 1):
                self.assert_rejected()
        self.write(["manifest.json"], compression=zipfile.ZIP_BZIP2)
        self.assert_rejected()
        self.write(["folder/manifest.json"])
        self.assert_rejected()
        self.source.write_bytes(b"broken")
        self.assert_rejected()

    def test_cancel_and_actual_stream_limit(self):
        self.write(["manifest.json", "a.png"])
        event = threading.Event()
        def progress(value):
            event.set()
        with self.assertRaises(Cancelled):
            with extract_petpack(self.source, self.stages, event, progress):
                pass
        self.assertEqual(list(self.stages.iterdir()), [])
        # Simulate a misleading declared size to exercise the actual-byte guard.
        with patch("pet_app.packages.archive._entries") as entries:
            with zipfile.ZipFile(self.source) as archive:
                entries.return_value = [(archive.getinfo("manifest.json"), "manifest.json", 1)]
            self.assert_rejected()

    def test_encrypted_flag_rejected_before_extraction(self):
        self.write(["manifest.json"])
        original = zipfile.ZipFile.infolist
        def flagged(archive):
            entries = original(archive)
            entries[0].flag_bits |= 1
            return entries
        with patch.object(zipfile.ZipFile, "infolist", flagged):
            self.assert_rejected()

    def test_crc_and_deflate_corruption_cleanup(self):
        self.write(["manifest.json"], compression=zipfile.ZIP_STORED)
        raw = self.source.read_bytes()
        self.source.write_bytes(raw.replace(b"{}", b"{]", 1))
        self.assert_rejected()
        self.write(["manifest.json"])
        raw = bytearray(self.source.read_bytes())
        name_length, extra_length = struct.unpack("<HH", raw[26:30])
        raw[30 + name_length + extra_length] = 0xff  # Invalid DEFLATE block type.
        self.source.write_bytes(raw)
        self.assert_rejected()

    def test_explicit_directory_entries_and_actual_total_guard(self):
        with zipfile.ZipFile(self.source, "w") as archive:
            archive.writestr("manifest.json", "{}")
            archive.writestr("animations/", "")
            archive.writestr("animations/idle/", "")
            archive.writestr("animations/idle/0.png", "{}")
        with extract_petpack(self.source, self.stages) as stage:
            self.assertTrue((stage / "animations/idle/0.png").is_file())
        self.write(["manifest.json", "a.png"])
        with zipfile.ZipFile(self.source) as archive:
            entries = [(item, item.filename, 2) for item in archive.infolist()]
        with patch("pet_app.packages.archive._entries", return_value=entries), patch("pet_app.packages.archive.MAX_TOTAL_BYTES", 3):
            self.assert_rejected()
