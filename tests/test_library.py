from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from package_fixtures import make_package
from pet_app.packages.library import Library


class LibraryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.library = Library(self.root / "library")

    def test_list_lookup_restart_and_bundled_identity(self):
        source = make_package(self.root / "test.petpack")
        imported = self.library.import_package(source, decoder=lambda *args: None)
        reopened = Library(self.root / "library")
        entries = reopened.list_entries()
        self.assertEqual([e.pet_id for e in entries], ["sample-cat", "test-cat"])
        self.assertTrue(entries[0].bundled)
        self.assertFalse(entries[1].bundled)
        self.assertEqual(reopened.get("TEST-CAT"), imported)
        self.assertEqual(imported.format_version, 1)
        self.assertIsNone(reopened.get("missing"))

    def test_broken_package_and_staging_do_not_hide_valid_entries(self):
        source = make_package(self.root / "test.petpack")
        entry = self.library.import_package(source, decoder=lambda *args: None)
        broken = self.library.pets / ("pet-" + "c" * 32)
        broken.mkdir()
        (broken / "manifest.json").write_text("broken")
        (self.library.staging / ("stage-" + "d" * 32)).mkdir()
        self.assertEqual(len(self.library.list_entries()), 2)
        self.assertEqual(len(self.library.issues), 1)
        self.assertEqual(self.library.get(entry.pet_id), entry)

    def test_listing_does_not_require_qt_or_decode_payload(self):
        # Qt unavailable must not affect metadata browsing. Corrupt body with a
        # valid PNG header is left for activation's full decoder to reject.
        source = make_package(self.root / "test.petpack")
        entry = self.library.import_package(source, decoder=lambda *args: None)
        frame = entry.root / "animations/idle/000.png"
        frame.write_bytes(frame.read_bytes()[:33])
        with patch.dict("sys.modules", {"PySide6": None, "pet_app.packages.images": None}):
            self.assertEqual(len(self.library.list_entries()), 2)
