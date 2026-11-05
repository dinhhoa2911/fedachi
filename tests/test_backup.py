from dataclasses import asdict
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from package_fixtures import make_package
from pet_app.backup import BackupError, backup_profile, restore_profile
from pet_app.packages.library import Library
from pet_app.paths import ProfilePaths
from pet_app.settings import Settings


@unittest.skipUnless(importlib.util.find_spec("PySide6"), "Qt PNG validation unavailable")
class BackupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.paths = ProfilePaths(self.root / "source/settings.json", self.root / "source")
        self.library = Library(self.paths.data / "library")
        self.library.import_package(make_package(self.root / "pet.petpack"))
        self.settings = Settings(x=-100, size=240, automatic=False, selected_pet_id="test-cat")
        self.settings.save(self.paths.settings)
        self.output = self.root / "backup.fetibak"

    def target(self, name="restored"):
        return ProfilePaths(self.root / name / "settings.json", self.root / name)

    def test_roundtrip_keeps_choice_assets_and_excludes_keys_logs_staging(self):
        original = self.paths.settings.read_bytes()
        extra = {**asdict(self.settings), "api_key": "DO_NOT_COPY"}
        self.paths.settings.write_text(json.dumps(extra))
        (self.paths.data / ".env").write_text("DO_NOT_COPY")
        (self.library.staging / "unrelated-secret.txt").write_text("DO_NOT_COPY")
        backup_profile(self.paths, self.output)
        with zipfile.ZipFile(self.output) as archive:
            self.assertNotIn(b"DO_NOT_COPY", archive.read("settings.json"))
            self.assertEqual(set(archive.namelist()) - {"settings.json", "backup.json"}, {"pets/00000000000000000000000000000000.petpack"})
        restored = self.target()
        restore_profile(self.output, restored)
        self.assertEqual(Settings.load(restored.settings), self.settings)
        self.assertEqual([e.pet_id for e in Library(restored.data / "library").list_entries()], ["sample-cat", "test-cat"])
        self.assertEqual(json.loads(self.paths.settings.read_text()), extra)
        self.assertTrue((self.library.staging / "unrelated-secret.txt").exists())

    def test_never_overwrite_existing_backup_or_profile(self):
        backup_profile(self.paths, self.output)
        old = self.output.read_bytes()
        with self.assertRaises(FileExistsError):
            backup_profile(self.paths, self.output)
        self.assertEqual(self.output.read_bytes(), old)
        before = self.paths.settings.read_bytes()
        with self.assertRaises(FileExistsError):
            restore_profile(self.output, self.paths)
        self.assertEqual(self.paths.settings.read_bytes(), before)

    def test_hash_corruption_and_extra_path_leave_no_profile(self):
        backup_profile(self.paths, self.output)
        for damage in ("settings.json", "../escape.txt"):
            corrupt = self.root / ("bad-" + str(len(damage)) + ".fetibak")
            with zipfile.ZipFile(self.output) as src, zipfile.ZipFile(corrupt, "w") as dst:
                for item in src.infolist():
                    dst.writestr(item, b"{}" if item.filename == damage else src.read(item))
                if damage.startswith(".."):
                    dst.writestr(damage, "bad")
            with self.assertRaises((BackupError, ValueError)):
                restore_profile(corrupt, self.target())
            self.assertFalse(self.target().data.exists())
            self.assertFalse((self.root / "escape.txt").exists())

    def test_failure_late_in_restore_removes_staging_and_leaves_source(self):
        backup_profile(self.paths, self.output)
        from unittest.mock import patch
        with patch.object(Settings, "save", side_effect=PermissionError("read only")):
            with self.assertRaises(PermissionError):
                restore_profile(self.output, self.target())
        self.assertFalse(self.target().data.exists())
        self.assertFalse(list(self.root.glob(".fetidachi-restore-*")))
        self.assertIsNotNone(self.library.get("test-cat"))

    def test_outer_decompression_budget_is_checked_before_import(self):
        import hashlib
        from unittest.mock import patch
        backup_profile(self.paths, self.output)
        with zipfile.ZipFile(self.output) as archive:
            files = {name: archive.read(name) for name in archive.namelist()}
        metadata = json.loads(files["backup.json"])
        name = metadata["pets"][0]["file"]
        files[name] = b"0" * 100000 + files[name]
        metadata["pets"][0]["sha256"] = hashlib.sha256(files[name]).hexdigest()
        files["backup.json"] = json.dumps(metadata).encode()
        compressed = self.root / "compressed.fetibak"
        with zipfile.ZipFile(compressed, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name, raw in files.items():
                archive.writestr(name, raw)
        self.assertLess(compressed.stat().st_size, 50000)
        with patch("pet_app.backup.MAX_BACKUP", 50000):
            with self.assertRaises(BackupError):
                restore_profile(compressed, self.target())
        self.assertFalse(self.target().data.exists())
