"""Bounded ZIP extraction with Windows-compatible path validation; no Qt."""
from contextlib import contextmanager
from pathlib import Path
import re
import shutil
import stat
import unicodedata
import uuid
import zipfile
import zlib

from pet_app.packages.manifest import ManifestError, MAX_MANIFEST_BYTES, MAX_FILE_BYTES, MAX_TOTAL_BYTES, _reparse

MAX_ARCHIVE_BYTES = 100 * 1024 * 1024
MAX_ENTRIES = 1000
CHUNK_BYTES = 64 * 1024
STAGE_NAME = re.compile(r"stage-[0-9a-f]{32}\Z")
PET_NAME = re.compile(r"pet-[0-9a-f]{32}\Z")
DEVICE = re.compile(r"(?:con|prn|aux|nul|com[1-9¹²³]|lpt[1-9¹²³])(?:\..*)?\Z", re.I)


class Cancelled(ManifestError):
    pass


def check_cancel(cancel=None):
    if cancel is not None and cancel.is_set():
        raise Cancelled("Đã hủy thao tác.")


def safe_name(name, directory=False):
    if not isinstance(name, str) or not name or name.startswith("/") or "\\" in name:
        raise ManifestError(f"Đường dẫn archive không hợp lệ: {name!r}")
    text = name[:-1] if directory and name.endswith("/") else name
    parts = text.split("/")
    for part in parts:
        if (not part or part in (".", "..") or part != part.rstrip(" .")
                or any(c in '<>:"\\|?*' or ord(c) < 32 or ord(c) == 127 for c in part)
                or DEVICE.fullmatch(part)):
            raise ManifestError(f"Tên không an toàn trên Windows: {name!r}")
    return text


def key(name):
    return unicodedata.normalize("NFC", name).casefold()


def checked_tree(root, path, pattern):
    """Verify every deletion target before recursive removal, never follow links."""
    root = Path(root)
    path = Path(path)
    if _reparse(root) or not pattern.fullmatch(path.name) or path.parent != root:
        raise ManifestError("Từ chối thao tác ngoài thư mục do ứng dụng quản lý.")
    if _reparse(path) or not path.resolve().is_relative_to(root.resolve()):
        raise ManifestError("Không thao tác symlink/junction trong thư viện.")
    for child in path.rglob("*"):
        if _reparse(child):
            raise ManifestError("Thư mục chứa symlink/junction; không xóa đệ quy.")
    return path


def remove_tree(root, path, pattern):
    shutil.rmtree(checked_tree(root, path, pattern))


def _entries(archive):
    entries = archive.infolist()
    if len(entries) > MAX_ENTRIES:
        raise ManifestError("Archive vượt giới hạn 1.000 entry.")
    nodes, explicit, total = {}, set(), 0
    files = []
    for entry in entries:
        directory = entry.is_dir()
        raw = entry.orig_filename
        name = safe_name(raw, directory)
        mode = entry.external_attr >> 16
        kind = stat.S_IFMT(mode)
        if (kind not in (0, stat.S_IFDIR if directory else stat.S_IFREG)
                or entry.external_attr & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            raise ManifestError(f"Không nhận symlink hoặc file đặc biệt: {name}")
        if entry.flag_bits & 1:
            raise ManifestError("Không hỗ trợ ZIP mã hóa.")
        if entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
            raise ManifestError("Chỉ hỗ trợ ZIP stored/deflate.")
        canonical = key(name)
        if canonical in explicit:
            raise ManifestError(f"Tên trùng trong archive: {name}")
        explicit.add(canonical)
        parts = name.split("/")
        for index in range(1, len(parts) + 1):
            prefix = "/".join(parts[:index])
            token = key(prefix)
            is_directory = index < len(parts) or directory
            previous = nodes.get(token)
            if previous and (previous[0] != prefix or not previous[1] or not is_directory):
                raise ManifestError(f"Xung đột tên file/thư mục Windows: {name}")
            nodes[token] = (prefix, is_directory)
        if directory:
            if entry.file_size:
                raise ManifestError("Directory entry không được chứa dữ liệu.")
            continue
        if name != "manifest.json" and not name.endswith(".png"):
            raise ManifestError(f"File không được phép trong gói: {name}")
        limit = MAX_MANIFEST_BYTES if name == "manifest.json" else MAX_FILE_BYTES
        if entry.file_size > limit:
            raise ManifestError(f"File vượt giới hạn dung lượng: {name}")
        total += entry.file_size
        if total > MAX_TOTAL_BYTES:
            raise ManifestError("Archive vượt 200 MiB giải nén.")
        files.append((entry, name, limit))
    if not any(name == "manifest.json" for _, name, _ in files):
        raise ManifestError("Gói phải có manifest.json tại thư mục gốc.")
    return files


@contextmanager
def extract_petpack(source, staging_parent, cancel=None, progress=None):
    """Yield private staging; always remove it on failure or when no longer needed."""
    source, staging_parent = Path(source), Path(staging_parent)
    stage = None
    try:
        if source.stat().st_size > MAX_ARCHIVE_BYTES:
            raise ManifestError("Gói vượt 100 MiB.")
        staging_parent.mkdir(parents=True, exist_ok=True)
        if _reparse(staging_parent):
            raise ManifestError("Staging không được là symlink/junction.")
        staging_parent = staging_parent.resolve()
        with zipfile.ZipFile(source) as archive:
            files = _entries(archive)
            check_cancel(cancel)
            stage = staging_parent / f"stage-{uuid.uuid4().hex}"
            stage.mkdir()
            total = 0
            expected = sum(entry.file_size for entry, _, _ in files) or 1
            for entry, name, limit in files:
                check_cancel(cancel)
                destination = stage.joinpath(*name.split("/"))
                if not destination.resolve().is_relative_to(stage):
                    raise ManifestError("Đường dẫn thoát staging.")
                destination.parent.mkdir(parents=True, exist_ok=True)
                actual = 0
                with archive.open(entry) as incoming, destination.open("xb") as outgoing:
                    while True:
                        check_cancel(cancel)
                        block = incoming.read(min(CHUNK_BYTES, limit - actual + 1))
                        if not block:
                            break
                        actual += len(block)
                        total += len(block)
                        if actual > limit or total > MAX_TOTAL_BYTES:
                            raise ManifestError("Dữ liệu giải nén thực tế vượt giới hạn.")
                        outgoing.write(block)
                        if progress:
                            progress(min(45, int(total * 45 / expected)))
                if actual != entry.file_size:
                    raise ManifestError(f"Kích thước thực tế không khớp: {name}")
        yield stage
    except (OSError, zipfile.BadZipFile, NotImplementedError, RuntimeError, zlib.error, EOFError) as error:
        raise ManifestError(f"Không giải nén được gói: {error}") from error
    finally:
        if stage is not None and stage.exists():
            remove_tree(staging_parent, stage, STAGE_NAME)
