"""Local display preferences shared by the HUD and Windows tray."""

from dataclasses import asdict, dataclass
import json
import re
from pathlib import Path
from tempfile import NamedTemporaryFile

from ultron.core.paths import get_config_dir


@dataclass(frozen=True)
class Appearance:
    name: str = "Ultron"
    color: str = "#ff2a1f"

    def __post_init__(self) -> None:
        if not isinstance(self.name, str):
            raise ValueError("Enter a name with 1 to 24 characters.")
        name = " ".join(self.name.split())
        if not 1 <= len(name) <= 24 or not any(char.isalnum() for char in name) or any(
            not (char.isalnum() or char in " -'") for char in name
        ):
            raise ValueError("Use 1 to 24 letters, numbers, spaces, apostrophes or hyphens.")
        if not isinstance(self.color, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", self.color):
            raise ValueError("Choose a color in #RRGGBB format.")
        object.__setattr__(self, "name", name)
        object.__setattr__(self, "color", self.color.lower())


def _path() -> Path:
    return get_config_dir() / "appearance.json"


def load_appearance() -> Appearance:
    try:
        values = json.loads(_path().read_text(encoding="utf-8"))
        return Appearance(**values)
    except (OSError, ValueError, TypeError):
        return Appearance()


def save_appearance(appearance: Appearance) -> None:
    path = _path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, prefix=".appearance-", delete=False
    ) as file:
        temporary = Path(file.name)
    try:
        temporary.write_text(json.dumps(asdict(appearance), ensure_ascii=False) + "\n", encoding="utf-8")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
