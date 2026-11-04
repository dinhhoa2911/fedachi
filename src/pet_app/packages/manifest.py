"""Strict v1 metadata and PNG-header validation without a Qt dependency."""
from dataclasses import dataclass
import json
from pathlib import Path
import re
import stat
import struct
from types import MappingProxyType
from typing import Mapping
import zlib

MAX_MANIFEST_BYTES = 1024 * 1024
MAX_FILE_BYTES = 8 * 1024 * 1024
MAX_TOTAL_BYTES = 200 * 1024 * 1024
MAX_DECODED_BYTES = 128 * 1024 * 1024
MAX_FILES = 1000
STATES = frozenset(("idle", "walk", "sleep", "drag"))


class ManifestError(ValueError):
    """Invalid or unusable local pet data, with user-readable context."""


@dataclass(frozen=True)
class Animation:
    frames: tuple[Path, ...]
    fps: int
    loop: bool
    size: tuple[int, int]
    anchor: tuple[int, int]


@dataclass(frozen=True)
class Manifest:
    root: Path
    pet_id: str
    name: str
    preview: Path
    animations: Mapping[str, Animation]

    def animation_for(self, state: str) -> Animation:
        return self.animations.get(state, self.animations["idle"])


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ManifestError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def _constant(value):
    raise ManifestError(f"Invalid JSON constant: {value}")


def _fields(value, required, context):
    if not isinstance(value, dict):
        raise ManifestError(f"{context}: expected an object")
    missing, unknown = required - value.keys(), value.keys() - required
    if missing or unknown:
        raise ManifestError(f"{context}: missing={sorted(missing)}, unknown={sorted(unknown)}")


def _integer(value, low, high, context):
    if type(value) is not int or not low <= value <= high:
        raise ManifestError(f"{context}: expected integer {low}..{high}")
    return value


def _pair(value, context, low, high):
    if not isinstance(value, list) or len(value) != 2:
        raise ManifestError(f"{context}: expected [x, y]")
    return tuple(_integer(n, low, high, context) for n in value)


def _reparse(path):
    info = path.lstat()
    return path.is_symlink() or bool(getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def _local_file(root, relative):
    if (not isinstance(relative, str) or not relative or relative.startswith("/")
            or any(c in relative for c in ("\\", ":"))
            or any(ord(c) < 32 for c in relative)
            or any(part in ("", ".", "..") for part in relative.split("/"))):
        raise ManifestError(f"Unsafe relative path: {relative!r}")
    path = root
    for part in relative.split("/"):
        path = path / part
        if _reparse(path):
            raise ManifestError(f"Symlink/junction is not allowed: {relative}")
    resolved = path.resolve()
    if not resolved.is_relative_to(root) or not resolved.is_file():
        raise ManifestError(f"Not a local regular file: {relative}")
    return resolved


def _png_size(path):
    if path.suffix != ".png":
        raise ManifestError(f"Expected .png file: {path}")
    if path.stat().st_size > MAX_FILE_BYTES:
        raise ManifestError(f"PNG exceeds 8 MiB: {path}")
    with path.open("rb") as stream:
        header = stream.read(33)
    if (len(header) != 33 or header[:8] != b"\x89PNG\r\n\x1a\n"
            or header[8:16] != b"\x00\x00\x00\x0dIHDR"
            or zlib.crc32(header[12:29]) != struct.unpack(">I", header[29:33])[0]):
        raise ManifestError(f"Invalid PNG header: {path}")
    width, height, depth, color, compression, filtering, interlace = struct.unpack(">IIBBBBB", header[16:29])
    if (not 1 <= width <= 1024 or not 1 <= height <= 1024 or depth != 8
            or color not in (4, 6) or compression or filtering or interlace not in (0, 1)):
        raise ManifestError(f"PNG must be 8-bit alpha, 1..1024 pixels per dimension: {path}")
    return width, height


def load_manifest(directory: str | Path) -> Manifest:
    """Read a local directory; PNG payloads are fully decoded by the Qt loader."""
    try:
        directory = Path(directory)
        if _reparse(directory):
            raise ManifestError("Pet root cannot be a symlink/junction")
        root = directory.resolve(strict=True)
        path = _local_file(root, "manifest.json")
        with path.open("rb") as stream:
            raw = stream.read(MAX_MANIFEST_BYTES + 1)
        if len(raw) > MAX_MANIFEST_BYTES:
            raise ManifestError("manifest.json exceeds 1 MiB")
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=_object, parse_constant=_constant)
        _fields(data, {"format_version", "id", "name", "preview", "animations"}, "manifest")
        _integer(data["format_version"], 1, 1, "format_version")
        if not isinstance(data["id"], str) or not re.fullmatch(r"[A-Za-z0-9-]{1,64}", data["id"]):
            raise ManifestError("id: expected 1..64 ASCII letters, digits or hyphens")
        if not isinstance(data["name"], str) or not 1 <= len(data["name"].strip()) <= 100:
            raise ManifestError("name: expected 1..100 nonblank characters")
        definitions = data["animations"]
        if not isinstance(definitions, dict) or "idle" not in definitions or definitions.keys() - STATES:
            raise ManifestError("animations: idle required; only idle/walk/sleep/drag allowed")
        files, animations = {}, {}

        def png(relative):
            path = _local_file(root, relative)
            if path not in files:
                files[path] = _png_size(path)
                if len(files) > MAX_FILES:
                    raise ManifestError("Too many unique PNG files (maximum 1000)")
            return path

        for state, value in definitions.items():
            _fields(value, {"frames", "fps", "loop", "size", "anchor"}, f"animations.{state}")
            fps = _integer(value["fps"], 1, 30, f"{state}.fps")
            if type(value["loop"]) is not bool:
                raise ManifestError(f"{state}.loop: expected boolean")
            size = _pair(value["size"], f"{state}.size", 1, 1024)
            anchor = _pair(value["anchor"], f"{state}.anchor", 0, 1023)
            if any(a >= s for a, s in zip(anchor, size)):
                raise ManifestError(f"{state}.anchor: must lie inside canvas")
            frames = value["frames"]
            if not isinstance(frames, list) or not 1 <= len(frames) <= 300:
                raise ManifestError(f"{state}.frames: expected 1..300 PNG paths")
            paths = tuple(png(frame) for frame in frames)
            if any(files[path] != size for path in paths):
                raise ManifestError(f"{state}: PNG dimensions differ from size")
            animations[state] = Animation(paths, fps, value["loop"], size, anchor)
        if len({(a.size, a.anchor) for a in animations.values()}) != 1:
            raise ManifestError("All animations must share size and anchor")
        preview = png(data["preview"])
        if files[preview] != animations["idle"].size:
            raise ManifestError("preview: PNG dimensions differ from canvas")
        if sum(p.stat().st_size for p in files) > MAX_TOTAL_BYTES:
            raise ManifestError("PNG files exceed 200 MiB")
        if sum(w * h * 4 for w, h in files.values()) > MAX_DECODED_BYTES:
            raise ManifestError("Decoded RGBA cache exceeds 128 MiB")
        return Manifest(root, data["id"], data["name"].strip(), preview, MappingProxyType(animations))
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError) as error:
        raise ManifestError(f"Cannot load local pet {directory}: {error}") from error
