"""Decode to QImage in a worker; QPixmap creation belongs to the GUI only."""
from dataclasses import dataclass
from pathlib import Path
from PySide6.QtGui import QImage, QImageReader

from pet_app.packages.archive import check_cancel
from pet_app.packages.manifest import Manifest, ManifestError, load_manifest


@dataclass(frozen=True)
class PreparedPet:
    manifest: Manifest
    images: dict[Path, QImage]


def _decode(manifest, cancel=None, progress=None):
    paths = {manifest.preview}
    for animation in manifest.animations.values():
        paths.update(animation.frames)
    expected = manifest.animations["idle"].size
    for index, path in enumerate(sorted(paths)):
        check_cancel(cancel)
        reader = QImageReader(str(path))
        reader.setAutoTransform(False)
        try:
            image = reader.read()
            message = reader.errorString()
        finally:
            # Close the QFile before raising: traceback references can otherwise
            # keep it open and prevent staging rollback on Windows.
            device = reader.device()
            if device is not None:
                device.close()
            del reader
        if image.isNull():
            raise ManifestError(f"Cannot decode PNG {path.name}: {message}")
        if (image.width(), image.height()) != expected or not image.hasAlphaChannel():
            raise ManifestError(f"Unexpected decoded size/alpha: {path.name}")
        image = image.convertToFormat(QImage.Format.Format_RGBA8888)
        if image.isNull():
            raise ManifestError(f"Cannot allocate RGBA image: {path.name}")
        if progress:
            progress(45 + int((index + 1) * 45 / len(paths)))
        yield path, image
    check_cancel(cancel)


def validate_images(manifest, cancel=None, progress=None):
    for _path, _image in _decode(manifest, cancel, progress):
        pass  # Do not retain a complete animation cache merely to validate an import.


def prepare_pet(directory, cancel=None, progress=None):
    manifest = load_manifest(directory)
    return PreparedPet(manifest, dict(_decode(manifest, cancel, progress)))
