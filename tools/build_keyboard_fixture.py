"""Original CC0 renderer fixture, not final Itachi Keyboard Buddy artwork."""
import argparse
import json
from pathlib import Path
import runpy

from tools.build_hamster_fixture import build_fixture, ROOT
from pet_app.packages.companion import load_companion


def build_keyboard_fixture(output):
    output = build_fixture(output)
    render = runpy.run_path(str(ROOT / "tools/generate_sample_pet.py"))["render"]
    config_path = output / "companion.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    config["keyboard"] = {}
    for name in ("idle", "type"):
        clip = output / "keyboard" / name
        clip.mkdir(parents=True)
        frames = []
        for index in range(8):
            image = render("idle", index, 8)
            # A tiny original keyboard and alternating paws; constant canvas/anchor.
            for y in range(138, 154):
                image.line((40, y), (140, y), (84, 98, 104, 255))
            for x in range(46, 136, 10):
                image.line((x, 142), (x+4, 142), (218, 228, 220, 255))
                image.line((x, 149), (x+4, 149), (218, 228, 220, 255))
            for x, phase in ((62, 0), (108, 1)):
                lift = 5 if name == "type" and (index + phase) % 2 else 0
                image.outlined_ellipse((x-8, 128-lift, x+8, 143-lift))
            filename = f"{index:03}.png"
            image.save(clip / filename)
            frames.append(filename)
        manifest = {"format_version": 1, "id": "keyboard-" + name + "-fixture",
                    "name": "Keyboard " + name + " technical fixture", "preview": frames[0],
                    "animations": {"idle": {"frames": frames, "fps": 8, "loop": True,
                                             "size": [180, 180], "anchor": [90, 154]}}}
        (clip / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        config["keyboard"][name] = "keyboard/" + name
    config_path.write_text(json.dumps(config, indent=2), encoding="utf-8")
    with (output / "SOURCE.md").open("a", encoding="utf-8") as stream:
        stream.write("\nKeyboard clips: original repository renderer plus procedural keyboard/paws. "
                     "CC0 technical fixture only, not approved Itachi art.\n")
    load_companion(output)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    print(build_keyboard_fixture(parser.parse_args().output))
