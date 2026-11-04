import importlib.util
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

from package_fixtures import make_package
from pet_app.packages.archive import Cancelled
from pet_app.packages.library import Library
from pet_app.packages.manifest import ManifestError, load_manifest


def no_decode(manifest, cancel, progress):
    pass


class ImporterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.library = Library(self.root / "library")
        self.source = make_package(self.root / "test.petpack")

    def assert_clean(self, count=0):
        self.assertEqual(list(self.library.staging.iterdir()), [])
        self.assertEqual(len(list(self.library.pets.iterdir())), count)

    def test_commit_duplicate_and_protected_sample(self):
        entry = self.library.import_package(self.source, decoder=no_decode)
        self.assertEqual(load_manifest(entry.root).pet_id, "test-cat")
        self.assertTrue(entry.root.name.startswith("pet-"))
        with self.assertRaisesRegex(ManifestError, "ID"):
            self.library.import_package(self.source, decoder=no_decode)
        make_package(self.source, "TEST-CAT")
        with self.assertRaisesRegex(ManifestError, "ID"):
            self.library.import_package(self.source, decoder=no_decode)
        make_package(self.source, "sample-cat")
        with self.assertRaisesRegex(ManifestError, "ID"):
            self.library.import_package(self.source, decoder=no_decode)
        self.assert_clean(1)

    def test_missing_frame_manifest_error_and_extra_file_rollback(self):
        for mutate in (lambda m, f: f.pop("animations/walk/000.png"),
                       lambda m, f: m.update(format_version=999),
                       lambda m, f: f.update({"extra.png": f["preview.png"]})):
            make_package(self.source, change=mutate)
            with self.assertRaises(ManifestError):
                self.library.import_package(self.source, decoder=no_decode)
            self.assert_clean()

    def test_decoder_failure_and_commit_failure_leave_no_partial_package(self):
        def fail(*args):
            raise ManifestError("decode failure")
        with self.assertRaisesRegex(ManifestError, "decode"):
            self.library.import_package(self.source, decoder=fail)
        self.assert_clean()
        with patch.object(Path, "rename", side_effect=OSError("disk failure")):
            with self.assertRaises(ManifestError):
                self.library.import_package(self.source, decoder=no_decode)
        self.assert_clean()

    def test_cancel_after_validation_rolls_back(self):
        event = threading.Event()
        def cancel(*args):
            event.set()
        with self.assertRaises(Cancelled):
            self.library.import_package(self.source, event, decoder=cancel)
        self.assert_clean()

    def test_owned_stale_stage_cleanup_and_busy_lock(self):
        stage = self.library.staging / ("stage-" + "a" * 32)
        stage.mkdir()
        (stage / "partial.png").write_bytes(b"partial")
        foreign = self.library.staging / "keep-user-data"
        foreign.mkdir()
        self.assertIsNone(self.library.cleanup_staging())
        self.assertFalse(stage.exists())
        self.assertTrue(foreign.exists())
        with self.library.write_lock():
            with self.assertRaisesRegex(ManifestError, "sử dụng"):
                with self.library.write_lock():
                    pass

    @unittest.skipUnless(importlib.util.find_spec("PySide6"), "Qt image decoder is unavailable")
    def test_full_qimage_decode_valid_and_corrupt_payload(self):
        entry = self.library.import_package(self.source)
        self.assertTrue(entry.preview.is_file())
        def corrupt(manifest, files):
            files["animations/walk/000.png"] = files["animations/walk/000.png"][:33]
        make_package(self.source, "broken-cat", corrupt)
        with self.assertRaisesRegex(ManifestError, "decode"):
            self.library.import_package(self.source)
        self.assert_clean(1)
