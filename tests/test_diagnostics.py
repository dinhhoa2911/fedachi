import logging
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from pet_app.diagnostics import LOGGER, close_logging, configure_logging, report_error


class DiagnosticTests(unittest.TestCase):
    def tearDown(self):
        close_logging()

    def test_rotation_bounded_and_private_data_not_written(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch("pet_app.diagnostics.MAX_LOG_BYTES", 256):
                configure_logging(directory)
                for _ in range(100):
                    report_error("job_failed", ValueError("TOP_SECRET C:/Users/Private/Family/pet.png"))
                LOGGER.error("PASSWORD-TOP_SECRET", exc_info=True)
            close_logging()
            files = list(Path(directory).glob("errors.log*"))
            self.assertEqual(len(files), 3)
            self.assertTrue(all(path.stat().st_size <= 256 for path in files))
            text = "".join(path.read_text() for path in files)
            self.assertIn("job_failed ValueError", text)
            self.assertNotIn("TOP_SECRET", text)
            self.assertNotIn("Private", text)

    def test_readonly_log_directory_does_not_crash(self):
        with patch.object(Path, "mkdir", side_effect=PermissionError("private path")):
            self.assertIsNone(configure_logging("unused"))
