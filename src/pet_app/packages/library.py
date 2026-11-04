"""Personal filesystem library and transactional importer, independent of widgets."""
from contextlib import contextmanager
from dataclasses import dataclass
import os
from pathlib import Path
import uuid

from pet_app.packages.archive import (PET_NAME, STAGE_NAME, check_cancel, checked_tree, extract_petpack, remove_tree)
from pet_app.packages.manifest import ManifestError, _reparse, load_manifest

SAMPLE_PET = Path(__file__).resolve().parents[1] / "assets/sample-cat"


@dataclass(frozen=True)
class PetEntry:
    pet_id: str
    name: str
    format_version: int
    root: Path
    preview: Path
    bundled: bool = False


def _directory(path):
    path = Path(path)
    if (path.exists() or path.is_symlink()) and _reparse(path):
        raise ManifestError("Thư viện không được là symlink/junction.")
    path.mkdir(parents=True, exist_ok=True)
    return path.resolve()


class Library:
    def __init__(self, root, sample=SAMPLE_PET):
        self.root = _directory(root)
        self.pets = _directory(self.root / "pets")
        self.staging = _directory(self.root / ".staging")
        self.sample = Path(sample)
        self.issues = []

    @contextmanager
    def write_lock(self):
        # An OS byte/file lock is released automatically after process termination.
        # The persistent lock file is deliberately never unlinked.
        if _reparse(self.root) or _reparse(self.pets) or _reparse(self.staging):
            raise ManifestError("Thư viện đã bị thay bằng symlink/junction.")
        path = self.root / ".library.lock"
        if path.is_symlink() or (path.exists() and _reparse(path)):
            raise ManifestError("Lock file không hợp lệ.")
        with path.open("a+b") as stream:
            if stream.tell() == 0:
                stream.write(b"0")
                stream.flush()
            stream.seek(0)
            try:
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as error:
                raise ManifestError("Thư viện đang được sử dụng; hãy thử lại sau.") from error
            try:
                yield
            finally:
                stream.seek(0)
                if os.name == "nt":
                    msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(stream.fileno(), fcntl.LOCK_UN)

    def _clean_staging(self):
        for path in self.staging.iterdir():
            if STAGE_NAME.fullmatch(path.name):
                remove_tree(self.staging, path, STAGE_NAME)

    def cleanup_staging(self):
        try:
            with self.write_lock():
                self._clean_staging()
            return None
        except (ManifestError, OSError) as error:
            return str(error)  # Startup still works while another process imports.

    def _manifests(self):
        yield load_manifest(self.sample), True
        for path in sorted(self.pets.iterdir()):
            if not PET_NAME.fullmatch(path.name):
                continue
            try:
                yield load_manifest(path), False
            except ManifestError:
                continue

    def list_entries(self):
        """Read metadata/PNG headers only; never decode animation payloads."""
        self.issues = []
        entries, seen = [], set()
        paths = [(self.sample, True)]
        try:
            if _reparse(self.pets):
                raise ManifestError("Thư mục pets là symlink/junction.")
            paths.extend((path, False) for path in sorted(self.pets.iterdir())
                         if PET_NAME.fullmatch(path.name))
        except (OSError, ManifestError) as error:
            self.issues.append(str(error))
        for path, bundled in paths:
            try:
                manifest = load_manifest(path)
                if manifest.pet_id.casefold() in seen:
                    raise ManifestError(f"ID trùng trong thư viện: {manifest.pet_id}")
                seen.add(manifest.pet_id.casefold())
                entries.append(PetEntry(manifest.pet_id, manifest.name, 1, manifest.root,
                                        manifest.preview, bundled))
            except ManifestError as error:
                self.issues.append(f"Bỏ qua {path.name}: {error}")
        return sorted(entries, key=lambda item: (not item.bundled, item.name.casefold(), item.pet_id))

    def get(self, pet_id):
        if not isinstance(pet_id, str):
            return None
        return next((entry for entry in self.list_entries() if entry.pet_id.casefold() == pet_id.casefold()), None)

    def delete(self, pet_id, cancel=None):
        """Remove only a registered imported pet. Return any deferred-cleanup warning."""
        try:
            with self.write_lock():
                entry = self.get(pet_id)
                if entry is None:
                    raise ManifestError("Không tìm thấy gói hợp lệ để xóa.")
                if entry.bundled:
                    raise ManifestError("Không được xóa mẫu đi kèm ứng dụng.")
                checked_tree(self.pets, entry.root, PET_NAME)
                check_cancel(cancel)
                trash = self.staging / f"stage-{uuid.uuid4().hex}"
                entry.root.rename(trash)
                # Once unregistered, partial OS cleanup cannot expose a broken pet.
                # Locked files remain quarantined for the next startup cleanup.
                try:
                    remove_tree(self.staging, trash, STAGE_NAME)
                except (OSError, ManifestError) as error:
                    return f"Đã gỡ khỏi thư viện; chưa dọn hết file tạm: {error}"
                return None
        except OSError as error:
            raise ManifestError(f"Không xóa được gói; thư viện giữ nguyên: {error}") from error

    def import_package(self, source, cancel=None, progress=None, decoder=None):
        if decoder is None:
            from pet_app.packages.images import validate_images
            decoder = validate_images
        try:
            with self.write_lock():
                self._clean_staging()
                with extract_petpack(source, self.staging, cancel, progress) as stage:
                    manifest = load_manifest(stage)
                    existing = {item.pet_id.casefold() for item, _ in self._manifests()}
                    if manifest.pet_id.casefold() in existing:
                        raise ManifestError(f"ID đã có trong thư viện: {manifest.pet_id}")
                    expected = {manifest.preview, stage / "manifest.json"}
                    for animation in manifest.animations.values():
                        expected.update(animation.frames)
                    actual = {p for p in stage.rglob("*") if p.is_file()}
                    if actual != expected:
                        raise ManifestError("Gói chứa file không được manifest tham chiếu.")
                    decoder(manifest, cancel, progress)
                    check_cancel(cancel)
                    destination = self.pets / f"pet-{uuid.uuid4().hex}"
                    if progress:
                        progress(95)
                    check_cancel(cancel)
                    preview = manifest.preview.relative_to(stage)
                    stage.rename(destination)  # Same volume; the only commit point.
                    return PetEntry(manifest.pet_id, manifest.name, 1, destination, destination / preview)
        except (OSError, MemoryError) as error:
            raise ManifestError(f"Không nhập được gói: {error}") from error
