"""Export the supplied local H2 companion with three-pass Drink Break playback."""
import argparse
import json
from pathlib import Path
import shutil

from pet_app.packages.companion import load_companion


def prepare(source, output):
    source, output = Path(source).resolve(), Path(output).resolve()
    if output == source or source in output.parents:
        raise ValueError("Output must be outside the source companion")
    config = json.loads((source / "companion.json").read_text(encoding="utf-8"))
    # Validate the source paths/resources using the target loop policy in a
    # disposable copy; never change the supplied PNGs or overwrite an export.
    output.mkdir(parents=True, exist_ok=False)
    shutil.copytree(source, output, dirs_exist_ok=True, symlinks=True)
    clip = (output / config["actions"]["drink_break"] / "manifest.json").resolve()
    if output not in clip.parents:
        raise ValueError("Drink clip must stay inside output")
    data = json.loads(clip.read_text(encoding="utf-8"))
    data["animations"]["idle"]["loop"] = True
    clip.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    load_companion(output)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(prepare(args.source, args.output))
