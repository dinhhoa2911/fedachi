"""Small reusable package fixtures, generated solely from the bundled sample."""
import json
from pathlib import Path
import zipfile

SAMPLE = Path(__file__).resolve().parents[1] / "src/pet_app/assets/sample-cat"


def make_package(destination, pet_id="test-cat", change=None):
    manifest = json.loads((SAMPLE / "manifest.json").read_text(encoding="utf-8"))
    manifest["id"] = pet_id
    files = {p.relative_to(SAMPLE).as_posix(): p.read_bytes() for p in SAMPLE.rglob("*.png")}
    if change:
        change(manifest, files)
    files["manifest.json"] = json.dumps(manifest).encode("utf-8")
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in files.items():
            archive.writestr(name, data)
    return destination
