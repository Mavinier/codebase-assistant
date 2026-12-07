from dataclasses import dataclass
from pathlib import Path

from codebase_assistant.domain.value_objects.symbol_location import SymbolLocation


@dataclass(frozen=True)
class ModuleDependency:
    source_path: Path
    target_path: Path
    module_specifier: str
    location: SymbolLocation

    def __post_init__(self) -> None:
        if not isinstance(self.source_path, Path) or not isinstance(
            self.target_path, Path
        ):
            raise TypeError("'source_path' and 'target_path' must be a Path instance")

        for attr in ("source_path", "target_path"):
            path = getattr(self, attr)
            if path.is_absolute() or ".." in path.parts:
                raise ValueError(f"'{attr}' must be relative and not contain '..'")

        if not isinstance(self.module_specifier, str):
            raise TypeError("'module_specifier' must be a string instance")

        if not self.module_specifier.strip():
            raise ValueError(
                "'module_specifier' must be a non-empty and not whitespace-only string"
            )

        if not isinstance(self.location, SymbolLocation):
            raise TypeError("'location' must be a SymbolLocation instance")
