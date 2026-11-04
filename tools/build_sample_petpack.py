"""Package the bundled, code-generated sample; no network or extra dependency."""
import argparse
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "src/pet_app/assets/sample-cat"


def build(destination: Path, pet_id=None, name=None):
    data = json.loads((SAMPLE / "manifest.json").read_text(encoding="utf-8"))
    paths = {"manifest.json", data["preview"]}
    for animation in data["animations"].values():
        paths.update(animation["frames"])
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for relative in sorted(paths):
            # Fixed timestamps make repeated output reproducible.
            entry = zipfile.ZipInfo(relative, date_time=(2026, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            payload = (SAMPLE / relative).read_bytes()
            if relative == "manifest.json" and (pet_id or name):
                payload_data = json.loads(payload)
                payload_data["id"] = pet_id or payload_data["id"]
                payload_data["name"] = name or payload_data["name"]
                payload = json.dumps(payload_data, indent=2).encode("utf-8")
            archive.writestr(entry, payload)
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("destination", nargs="?", type=Path, default=ROOT / "samples/sample-cat.petpack")
    parser.add_argument("--pet-id")
    parser.add_argument("--name")
    args = parser.parse_args()
    print(build(args.destination, args.pet_id, args.name))
