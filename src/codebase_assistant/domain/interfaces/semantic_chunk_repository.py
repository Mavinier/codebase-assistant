from typing import Protocol, Sequence

from codebase_assistant.domain.entities.semantic_chunk import SemanticChunk


class SemanticChunkRepository(Protocol):
    def save_many(self, repository_id: str, chunks: Sequence[SemanticChunk]) -> None: ...
