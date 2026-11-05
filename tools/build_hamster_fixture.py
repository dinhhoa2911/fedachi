"""Create a disposable local companion fixture, never a personal pet or ZIP."""
import argparse
import json
import math
from pathlib import Path
import runpy
import shutil

ROOT = Path(__file__).resolve().parents[1]


def build_fixture(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    source = ROOT / "src/pet_app/assets/sample-cat"
    shutil.copytree(source, output / "base")
    generator = runpy.run_path(str(ROOT / "tools/generate_sample_pet.py"))
    action = output / "actions/wheel_run"
    action.mkdir(parents=True)
    frames = []
    for index in range(4):
        # Original CC0 code-rendered cat plus wheel/spokes: technical placeholder.
        image = generator["render"]("walk", index, 4)
        image.outlined_ellipse((6, 6, 174, 174))
        for spoke in range(6):
            angle = index*math.pi/12 + spoke*math.pi/3
            image.line((90, 90), (90+78*math.cos(angle), 90+78*math.sin(angle)))
        name = f"{index:03}.png"
        image.save(action / name)
        frames.append(name)
    geometry = json.loads((source / "manifest.json").read_text(encoding="utf-8"))["animations"]["idle"]
    manifest = {"format_version": 1, "id": "wheel-run-fixture", "name": "Wheel Run technical fixture",
                "preview": frames[0], "animations": {"idle": {"frames": frames, "fps": 8,
                "loop": True, "size": geometry["size"], "anchor": geometry["anchor"]}}}
    (action / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    config = {"companion_version": 1, "species": "hamster", "base": "base",
              "actions": {"wheel_run": "actions/wheel_run"}}
    (output / "companion.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
    (output / "SOURCE.md").write_text(
        "# Technical fixture only\n\nGenerated locally from the repository's CC0 sample-cat renderer "
        "(see base/SOURCE.md) plus procedural wheel/spokes. No personal photos, AI calls or downloads. "
        "This cat/wheel tests clip plumbing; it is not final Itachi artwork or visual acceptance. "
        "companion.json is a local contract, not an importable v1 ZIP.\n", encoding="utf-8")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    print(build_fixture(args.output))
