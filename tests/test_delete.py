from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from package_fixtures import make_package
from pet_app.packages.library import Library
from pet_app.packages.manifest import ManifestError


class DeleteTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.library = Library(self.root / "library")
        self.entry = self.library.import_package(make_package(self.root / "test.petpack"), decoder=lambda *args: None)

    def test_delete_only_imported_pet_and_protect_other_paths(self):
        outside = self.root / "personal-files"
        outside.mkdir()
        (outside / "keep.txt").write_text("keep")
        for pet_id in ("sample-cat", "../personal-files", "missing"):
            with self.assertRaises(ManifestError):
                self.library.delete(pet_id)
        self.assertEqual((outside / "keep.txt").read_text(), "keep")
        self.assertIsNone(self.library.delete("test-cat"))
        self.assertIsNone(self.library.get("test-cat"))
        self.assertFalse(self.entry.root.exists())

    def test_rename_failure_preserves_entry(self):
        with patch.object(Path, "rename", side_effect=PermissionError("locked")):
            with self.assertRaises(ManifestError):
                self.library.delete("test-cat")
        self.assertEqual(self.library.get("test-cat"), self.entry)

    def test_cleanup_failure_quarantines_and_next_start_cleans(self):
        with patch("pet_app.packages.library.remove_tree", side_effect=PermissionError("locked")):
            warning = self.library.delete("test-cat")
        self.assertIsNotNone(warning)
        self.assertIsNone(self.library.get("test-cat"))
        self.assertEqual(len(list(self.library.staging.iterdir())), 1)
        self.assertIsNone(self.library.cleanup_staging())
        self.assertEqual(list(self.library.staging.iterdir()), [])

    def test_reparse_target_refused_before_deletion(self):
        from pet_app.packages.manifest import _reparse
        with patch("pet_app.packages.archive._reparse", side_effect=lambda p: p == self.entry.root or _reparse(p)):
            with self.assertRaises(ManifestError):
                self.library.delete("test-cat")
        self.assertTrue(self.entry.root.is_dir())
