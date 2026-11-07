"""Explicit local companion reader. Does not extend v1 ZIPs or activate UI."""
from dataclasses import dataclass, field
import json
from pathlib import Path
from types import MappingProxyType
from typing import Mapping

from pet_app.domain.hamster_actions import ACTIONS
from pet_app.packages.manifest import (
    Manifest, ManifestError, load_manifest, _local_file, _object, _constant,
    _fields, _integer, _reparse, MAX_MANIFEST_BYTES, MAX_FILES,
    MAX_TOTAL_BYTES, MAX_DECODED_BYTES,
)


@dataclass(frozen=True)
class Companion:
    base: Manifest
    clips: Mapping[str, Manifest]
    keyboard: Mapping[str, Manifest] = field(default_factory=lambda: MappingProxyType({}))

    @property
    def durations(self):
        return MappingProxyType({name: ACTIONS[name].seconds or
                                 ACTIONS[name].passes * len(clip.animations["idle"].frames)/clip.animations["idle"].fps
                                 for name, clip in self.clips.items()})


def load_companion(directory):
    try:
        directory = Path(directory)
        if _reparse(directory):
            raise ManifestError("Companion root cannot be a link")
        root = directory.resolve(strict=True)
        path = _local_file(root, "companion.json")
        with path.open("rb") as stream:
            raw = stream.read(MAX_MANIFEST_BYTES + 1)
        if len(raw) > MAX_MANIFEST_BYTES:
            raise ManifestError("companion.json exceeds 1 MiB")
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=_object, parse_constant=_constant)
        required = {"companion_version", "species", "base", "actions"}
        _fields(data, required | ({"keyboard"} if isinstance(data, dict) and "keyboard" in data else set()), "companion")
        _integer(data["companion_version"], 1, 1, "companion_version")
        if data["species"] != "hamster":
            raise ManifestError("Explicit species hamster required")
        if not isinstance(data["actions"], dict) or data["actions"].keys() - ACTIONS.keys():
            raise ManifestError("Unknown action catalog")
        roots = set()

        def read_clip(relative):
            if not isinstance(relative, str):
                raise ManifestError("Expected clip directory")
            manifest_path = _local_file(root, relative + "/manifest.json")
            if manifest_path.parent in roots:
                raise ManifestError("Duplicate clip directory")
            roots.add(manifest_path.parent)
            return load_manifest(manifest_path.parent)

        base = read_clip(data["base"])
        geometry = base.animations["idle"]
        clips = {}
        for name, relative in data["actions"].items():
            clip = read_clip(relative)
            if set(clip.animations) != {"idle"}:
                raise ManifestError("Action clip must contain only the idle slot")
            animation = clip.animations["idle"]
            if (animation.size, animation.anchor) != (geometry.size, geometry.anchor):
                raise ManifestError("Action canvas/anchor must match base")
            if animation.loop != ACTIONS[name].loop:
                raise ManifestError("Clip loop differs from action catalog")
            clips[name] = clip
        keyboard = {}
        if "keyboard" in data:
            _fields(data["keyboard"], {"idle", "type"}, "keyboard")
            for name, relative in data["keyboard"].items():
                clip = read_clip(relative)
                animation = clip.animations["idle"]
                if (set(clip.animations) != {"idle"} or not animation.loop or
                        (animation.size, animation.anchor) != (geometry.size, geometry.anchor)):
                    raise ManifestError("Keyboard clip must loop and match base geometry")
                keyboard[name] = clip
        files = {}
        for manifest in (base, *clips.values(), *keyboard.values()):
            files[manifest.preview] = geometry.size
            for animation in manifest.animations.values():
                files.update((path, animation.size) for path in animation.frames)
        if (len(files) > MAX_FILES or sum(p.stat().st_size for p in files) > MAX_TOTAL_BYTES or
                sum(w*h*4 for w, h in files.values()) > MAX_DECODED_BYTES):
            raise ManifestError("Combined companion resource budget exceeded")
        return Companion(base, MappingProxyType(clips), MappingProxyType(keyboard))
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError) as error:
        raise ManifestError("Cannot read local companion") from error
