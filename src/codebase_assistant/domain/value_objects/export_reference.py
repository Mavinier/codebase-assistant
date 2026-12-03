from dataclasses import dataclass
from pathlib import Path

from codebase_assistant.domain.value_objects.symbol_location import SymbolLocation


@dataclass(frozen=True)
class ExportReference:
    file_path: Path
    local_name: str
    exported_name: str
    location: SymbolLocation

    def __post_init__(self) -> None:
        if not isinstance(self.file_path, Path):
            raise TypeError("'file_path' must be a Path instance")

        if self.file_path.is_absolute() or ".." in self.file_path.parts:
            raise ValueError("'file_path' must be relative and not contain '..'")

        if not isinstance(self.local_name, str) or not isinstance(
            self.exported_name, str
        ):
            raise TypeError(
                "'local_name' and 'exported_name' must be a string instance"
            )

        if not self.local_name.strip() or not self.exported_name.strip():
            raise ValueError(
                "'local_name' and 'exported_name' must be a non-empty "
                "and not whitespace-only string"
            )

        if not isinstance(self.location, SymbolLocation):
            raise TypeError("'location' must be a SymbolLocation instance")
