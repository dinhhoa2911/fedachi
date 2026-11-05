"""Whitelisted local profile backups; restore atomically to a NEW profile only."""
from contextlib import nullcontext
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import re
import tempfile
import zipfile

from pet_app import __version__
from pet_app.packages.library import Library
from pet_app.packages.manifest import _object, _constant
from pet_app.paths import ProfilePaths
from pet_app.settings import Settings

MAX_BACKUP = 512 * 1024 * 1024
MAX_RESTORED = 2 * 1024**3
MAX_META = 1024 * 1024
MAX_PACK = 100 * 1024 * 1024
MAX_PETS = 1000
PACK_NAME = re.compile(r"pets/[0-9a-f]{32}\.petpack\Z")


class BackupError(ValueError):
    pass


def _json(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_object, parse_constant=_constant)


def _hash(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _read(archive, info, maximum):
    if info.file_size > maximum or info.flag_bits & 1 or info.compress_type not in (0, 8):
        raise BackupError("Backup có entry vượt giới hạn, mã hóa hoặc kiểu nén không hỗ trợ.")
    with archive.open(info) as stream:
        raw = stream.read(maximum + 1)
    if len(raw) > maximum or len(raw) != info.file_size:
        raise BackupError("Dung lượng backup thực tế không hợp lệ.")
    return raw


def _settings(raw):
    data = _json(raw)
    if not isinstance(data, dict) or set(data) != set(asdict(Settings())):
        raise BackupError("Settings trong backup không đúng schema.")
    if any(type(data[key]) is not int for key in ("x", "y", "size")):
        raise BackupError("Settings có tọa độ/kích thước sai kiểu.")
    if not 96 <= data["size"] <= 320 or any(type(data[key]) is not bool for key in ("on_top", "automatic")):
        raise BackupError("Settings có kích thước/chế độ không hợp lệ.")
    if not isinstance(data["selected_pet_id"], str) or not re.fullmatch(r"[A-Za-z0-9-]{1,64}", data["selected_pet_id"]):
        raise BackupError("Settings có ID không hợp lệ.")
    return Settings(**data)


def backup_profile(paths: ProfilePaths, destination):
    from pet_app.packages.images import validate_images
    destination = Path(destination).resolve()
    if destination.exists() or destination.is_symlink():
        raise FileExistsError("File sao lưu đã có; hãy chọn tên mới để giữ bản cũ.")
    if paths.settings.exists():
        if paths.settings.stat().st_size > MAX_META or not isinstance(_json(paths.settings.read_bytes()), dict):
            raise BackupError("Settings nguồn không đọc được.")
    settings = Settings.load(paths.settings)
    library_root = paths.data / "library"
    library = Library(library_root) if library_root.exists() else None
    destination.parent.mkdir(parents=True, exist_ok=True)
    with (library.write_lock() if library else nullcontext()):
        entries = [entry for entry in library.list_entries() if not entry.bundled] if library else []
        if library and library.issues:
            raise BackupError("Thư viện có gói lỗi; chưa thể tạo bản sao đầy đủ.")
        if len(entries) > MAX_PETS:
            raise BackupError("Thư viện vượt giới hạn backup.")
        valid_ids = {entry.pet_id.casefold() for entry in entries} | {"sample-cat"}
        if settings.selected_pet_id.casefold() not in valid_ids:
            raise BackupError("Lựa chọn đã lưu không còn trong thư viện; hãy mở app chọn lại trước khi sao lưu.")
        with tempfile.TemporaryDirectory(prefix="fetidachi-backup-", dir=destination.parent) as temporary:
            stage = Path(temporary)
            metadata = {"format_version": 1, "app_version": __version__, "pets": []}
            settings_raw = json.dumps(asdict(settings), indent=2).encode("utf-8")
            metadata["settings_sha256"] = hashlib.sha256(settings_raw).hexdigest()
            output = stage / "profile.fetibak"
            restored_bytes = 0
            with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_STORED) as outer:
                outer.writestr("settings.json", settings_raw)
                for index, entry in enumerate(entries):
                    from pet_app.packages.manifest import load_manifest
                    manifest = load_manifest(entry.root)
                    validate_images(manifest)
                    files = {entry.root / "manifest.json", manifest.preview}
                    for animation in manifest.animations.values():
                        files.update(animation.frames)
                    restored_bytes += sum(path.stat().st_size for path in files)
                    if restored_bytes > MAX_RESTORED:
                        raise BackupError("Dữ liệu khôi phục vượt 2 GiB.")
                    packed = stage / f"{index:032x}.petpack"
                    with zipfile.ZipFile(packed, "w", compression=zipfile.ZIP_DEFLATED) as inner:
                        for path in sorted(files):
                            inner.write(path, path.relative_to(entry.root).as_posix())
                    if packed.stat().st_size > MAX_PACK:
                        raise BackupError("Một gói backup vượt 100 MiB.")
                    member = f"pets/{index:032x}.petpack"
                    metadata["pets"].append({"file": member, "id": entry.pet_id, "sha256": _hash(packed)})
                    outer.write(packed, member)
                outer.writestr("backup.json", json.dumps(metadata, indent=2))
            if output.stat().st_size > MAX_BACKUP:
                raise BackupError("Backup vượt 512 MiB.")
            output.rename(destination)  # Same volume, no overwrite on Windows.
    return destination


def restore_profile(source, paths: ProfilePaths):
    source, target = Path(source), paths.data.resolve()
    if paths.settings.resolve() != target / "settings.json":
        raise BackupError("Khôi phục cần profile chung config/data; dùng --profile-dir mới.")
    if target.exists() or target.is_symlink():
        raise FileExistsError("Profile đích đã có. Chọn --profile-dir mới, không ghi đè dữ liệu hiện tại.")
    if source.stat().st_size > MAX_BACKUP:
        raise BackupError("Backup vượt 512 MiB.")
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(source) as archive:
        infos = archive.infolist()
        if (len(infos) > MAX_PETS + 2 or len({item.filename.casefold() for item in infos}) != len(infos)
                or sum(item.file_size for item in infos) > MAX_BACKUP):
            raise BackupError("Backup có tên trùng hoặc quá nhiều entry.")
        entries = {item.filename: item for item in infos}
        if "backup.json" not in entries or "settings.json" not in entries:
            raise BackupError("Thiếu metadata/settings backup.")
        metadata = _json(_read(archive, entries["backup.json"], MAX_META))
        if (not isinstance(metadata, dict) or set(metadata) != {"format_version", "app_version", "pets", "settings_sha256"}
                or type(metadata["format_version"]) is not int or metadata["format_version"] != 1
                or not isinstance(metadata["app_version"], str) or len(metadata["app_version"]) > 64
                or not isinstance(metadata["pets"], list) or len(metadata["pets"]) > MAX_PETS):
            raise BackupError("Phiên bản/schema backup không hỗ trợ.")
        names, ids = set(), set()
        for pet in metadata["pets"]:
            if (not isinstance(pet, dict) or set(pet) != {"file", "id", "sha256"}
                    or not isinstance(pet["file"], str) or not PACK_NAME.fullmatch(pet["file"])
                    or not isinstance(pet["id"], str) or not re.fullmatch(r"[A-Za-z0-9-]{1,64}", pet["id"])
                    or pet["file"] in names or pet["id"].casefold() in ids):
                raise BackupError("Danh mục pet backup không hợp lệ.")
            names.add(pet["file"])
            ids.add(pet["id"].casefold())
        if set(entries) != names | {"settings.json", "backup.json"}:
            raise BackupError("Backup có file lạ/thiếu; không giải nén tùy ý.")
        settings_raw = _read(archive, entries["settings.json"], MAX_META)
        if hashlib.sha256(settings_raw).hexdigest() != metadata["settings_sha256"]:
            raise BackupError("Hash settings không khớp.")
        settings = _settings(settings_raw)
        if settings.selected_pet_id.casefold() not in ids | {"sample-cat"}:
            raise BackupError("Backup thiếu thú cưng đang chọn.")
        with tempfile.TemporaryDirectory(prefix=".fetidachi-restore-", dir=target.parent) as temporary:
            stage = Path(temporary)
            library = Library(stage / "library")
            restored_bytes = 0
            for pet in metadata["pets"]:
                raw = _read(archive, entries[pet["file"]], MAX_PACK)
                if hashlib.sha256(raw).hexdigest() != pet["sha256"]:
                    raise BackupError("Hash petpack không khớp.")
                packed = stage / "incoming.petpack"  # Fixed local name, never archive paths.
                packed.write_bytes(raw)
                with zipfile.ZipFile(packed) as inner:
                    restored_bytes += sum(item.file_size for item in inner.infolist())
                    if restored_bytes > MAX_RESTORED:
                        raise BackupError("Dữ liệu khôi phục vượt 2 GiB.")
                entry = library.import_package(packed)
                if entry.pet_id != pet["id"]:
                    raise BackupError("ID không khớp danh mục backup.")
                packed.unlink()
            settings.save(stage / "settings.json")
            if target.exists() or target.is_symlink():
                raise FileExistsError("Profile đích vừa được tạo bởi ứng dụng khác; không ghi đè.")
            stage.rename(target)  # New profile appears only after all checks succeed.
    return paths
