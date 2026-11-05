"""Run explicitly with QT_QPA_PLATFORM=windows, using disposable native widgets."""
import os
from pathlib import Path
import sys
import tempfile
import unittest


@unittest.skipUnless(sys.platform == "win32" and os.environ.get("QT_QPA_PLATFORM") == "windows",
                     "Native Windows regression requires explicit windows QPA")
class NativeRenderTests(unittest.TestCase):
    def test_new_shape_is_painted_and_os_routes_transparent_points(self):
        from tools.check_native_render import run
        with tempfile.TemporaryDirectory() as temporary:
            self.assertEqual(run(Path(temporary) / "report.json"), 0)
