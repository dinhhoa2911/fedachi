"""Explicit profiles for tests/recovery; default Qt identity stays unchanged."""
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProfilePaths:
    settings: Path
    data: Path

    @classmethod
    def resolve(cls, profile=None):
        if profile is not None:
            root = Path(profile).resolve()
            return cls(root / "settings.json", root)
        from PySide6.QtCore import QStandardPaths
        return cls(Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppConfigLocation)) / "settings.json",
                   Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation)))
