import hashlib
import json
from dataclasses import asdict
from pathlib import Path

from codebase_assistant.domain.value_objects.chunk_id import ChunkId
from codebase_assistant.domain.value_objects.commit_sha import CommitSHA
from codebase_assistant.domain.value_objects.symbol_id import SymbolId
from codebase_assistant.domain.value_objects.symbol_location import SymbolLocation


class ChunkIdGenerator:
    def generate(
        self,
        repository_id: str,
        commit_sha: CommitSHA,
        file_path: Path,
        location: SymbolLocation,
        content: str,
        symbol_id: SymbolId | None,
    ) -> ChunkId:
        if not isinstance(repository_id, str):
            raise TypeError("'repository_id' must be a string instance")

        if not repository_id.strip():
            raise ValueError(
                "'repository_id' must be a non-empty and not whitespace-only string"
            )

        if not isinstance(commit_sha, CommitSHA):
            raise TypeError("'commit_sha' must be a CommitSHA instance")

        if not isinstance(file_path, Path):
            raise TypeError("'file_path' must be a Path instance")

        if file_path.is_absolute() or ".." in file_path.parts:
            raise ValueError("'file_path' must be relative and not contain '..'")

        if not isinstance(location, SymbolLocation):
            raise TypeError("'location' must be a SymbolLocation instance")

        if not isinstance(content, str):
            raise TypeError("'content' must be a string instance")

        if not content.strip():
            raise ValueError(
                "'content' must be a non-empty and not whitespace-only string"
            )

        if symbol_id is not None and not isinstance(symbol_id, SymbolId):
            raise TypeError("'symbol_id' must be a SymbolId instance or None")

        chunk_id_generator_dict = {
            "repository_id": repository_id,
            "commit_sha": commit_sha.value,
            "file_path": file_path.as_posix(),
            "location": asdict(location),
            "content": content,
            "symbol_id": symbol_id.value if symbol_id is not None else None,
        }

        serialized_json = json.dumps(
            chunk_id_generator_dict,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        )

        return ChunkId(hashlib.sha256(serialized_json.encode("utf-8")).hexdigest())
