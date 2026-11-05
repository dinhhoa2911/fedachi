"""Small, atomic JSON settings store; corrupt settings fall back to defaults."""
from dataclasses import dataclass, asdict
import json
import re
from pathlib import Path


@dataclass
class Settings:
    x: int = 100
    y: int = 100
    size: int = 180
    on_top: bool = True
    selected_pet_id: str = "sample-cat"
    automatic: bool = True

    @classmethod
    def load(cls, path: Path):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                return cls()
            result = cls()
            for key in ("x", "y", "size"):
                if type(data.get(key)) is int:
                    setattr(result, key, data[key])
            result.size = max(96, min(320, result.size))
            if type(data.get("on_top")) is bool:
                result.on_top = data["on_top"]
            if type(data.get("automatic")) is bool:
                result.automatic = data["automatic"]
            selected = data.get("selected_pet_id")
            if isinstance(selected, str) and re.fullmatch(r"[A-Za-z0-9-]{1,64}", selected):
                result.selected_pet_id = selected
            return result
        except (OSError, ValueError):
            return cls()

    def save(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(".tmp")
        temporary.write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")
        temporary.replace(path)
