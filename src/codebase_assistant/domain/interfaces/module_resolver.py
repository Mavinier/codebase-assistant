from collections.abc import Collection
from pathlib import Path
from typing import Protocol

from codebase_assistant.domain.value_objects.import_reference import ImportReference


class ModuleResolverProtocol(Protocol):
    def resolve(
        self, import_reference: ImportReference, repository_files: Collection[Path]
    ) -> Path | None: ...
