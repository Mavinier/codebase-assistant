from dataclasses import dataclass, field
from pathlib import Path

from codebase_assistant.domain.value_objects.chunk_id import ChunkId
from codebase_assistant.domain.value_objects.commit_sha import CommitSHA
from codebase_assistant.domain.value_objects.symbol_id import SymbolId
from codebase_assistant.domain.value_objects.symbol_location import SymbolLocation


@dataclass(frozen=True)
class SemanticChunk:
    id: ChunkId
    content: str = field(compare=False)
    commit_sha: CommitSHA = field(compare=False)
    path: Path = field(compare=False)
    location: SymbolLocation = field(compare=False)
    symbol_id: SymbolId | None = field(compare=False)

    def __post_init__(self) -> None:
        if not isinstance(self.id, ChunkId):
            raise TypeError("'id' must be a ChunkId instance")

        if not isinstance(self.content, str):
            raise TypeError("'content' must be a string instance")

        if not self.content.strip():
            raise ValueError(
                "'content' must be a non-empty and not whitespace-only string"
            )

        if not isinstance(self.commit_sha, CommitSHA):
            raise TypeError("'commit_sha' must be a CommitSHA instance")

        if not isinstance(self.path, Path):
            raise TypeError("'path' must be a Path instance")

        if self.path.is_absolute() or ".." in self.path.parts:
            raise ValueError("'path' must be relative and not contain '..'")

        if not isinstance(self.location, SymbolLocation):
            raise TypeError("'location' must be a SymbolLocation instance")

        if self.symbol_id is not None and not isinstance(self.symbol_id, SymbolId):
            raise TypeError("'symbol_id' must be a SymbolId instance or None")
