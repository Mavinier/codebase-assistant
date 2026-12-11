# pyright: reportArgumentType=false
# pyright: reportAttributeAccessIssue=false

from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from codebase_assistant.domain.entities.semantic_chunk import SemanticChunk
from codebase_assistant.domain.value_objects.chunk_id import ChunkId
from codebase_assistant.domain.value_objects.commit_sha import CommitSHA
from codebase_assistant.domain.value_objects.symbol_id import SymbolId
from codebase_assistant.domain.value_objects.symbol_location import SymbolLocation

location = SymbolLocation(1, 1, 2, 5)


def test_valid_semantic_chunk() -> None:
    semantic_chunk = SemanticChunk(
        ChunkId("4368cef0e6dda8c606f5848b5471c6088dbca5412d4dad37e39674e386aab500"),
        " some-content  ",
        CommitSHA("f4ec1cf234ecdc6f98beeaea1274fe5c7f90347c"),
        Path("src/domain/service/typescript.ts"),
        location,
        SymbolId("18482fb146ff52c24fc9cc19712efe9ba852e3427e59d36efff76f20f6d1d4c6"),
    )

    assert isinstance(semantic_chunk, SemanticChunk)
    assert semantic_chunk.id == ChunkId(
        "4368cef0e6dda8c606f5848b5471c6088dbca5412d4dad37e39674e386aab500"
    )
    assert semantic_chunk.content == " some-content  "
    assert semantic_chunk.commit_sha == CommitSHA(
        "f4ec1cf234ecdc6f98beeaea1274fe5c7f90347c"
    )
    assert semantic_chunk.path == Path("src/domain/service/typescript.ts")
    assert semantic_chunk.location == SymbolLocation(1, 1, 2, 5)
    assert semantic_chunk.symbol_id == SymbolId(
        "18482fb146ff52c24fc9cc19712efe9ba852e3427e59d36efff76f20f6d1d4c6"
    )


def test_valid_semantic_chunk_without_symbol_id() -> None:
    semantic_chunk = SemanticChunk(
        ChunkId("4368cef0e6dda8c606f5848b5471c6088dbca5412d4dad37e39674e386aab500"),
        "some-content",
        CommitSHA("f4ec1cf234ecdc6f98beeaea1274fe5c7f90347c"),
        Path("src/domain/service/typescript.ts"),
        location,
        None,
    )

    assert isinstance(semantic_chunk, SemanticChunk)
    assert semantic_chunk.id == ChunkId(
        "4368cef0e6dda8c606f5848b5471c6088dbca5412d4dad37e39674e386aab500"
    )
    assert semantic_chunk.content == "some-content"
    assert semantic_chunk.commit_sha == CommitSHA(
        "f4ec1cf234ecdc6f98beeaea1274fe5c7f90347c"
    )
    assert semantic_chunk.path == Path("src/domain/service/typescript.ts")
    assert semantic_chunk.location == SymbolLocation(1, 1, 2, 5)
    assert semantic_chunk.symbol_id is None


def test_semantic_chunk_is_immutable() -> None:
    semantic_chunk = SemanticChunk(
        ChunkId("4368cef0e6dda8c606f5848b5471c6088dbca5412d4dad37e39674e386aab500"),
        "some-content",
        CommitSHA("f4ec1cf234ecdc6f98beeaea1274fe5c7f90347c"),
        Path("src/domain/service/typescript.ts"),
        location,
        None,
    )

    with pytest.raises(FrozenInstanceError):
        semantic_chunk.content = "new content"


def test_semantic_chunk_is_equal() -> None:
    semantic_chunk_a = SemanticChunk(
        ChunkId("4368cef0e6dda8c606f5848b5471c6088dbca5412d4dad37e39674e386aab500"),
        "some-content",
        CommitSHA("f4ec1cf234ecdc6f98beeaea1274fe5c7f90347c"),
        Path("src/domain/service/typescript.ts"),
        location,
        None,
    )

    semantic_chunk_b = SemanticChunk(
        ChunkId("4368cef0e6dda8c606f5848b5471c6088dbca5412d4dad37e39674e386aab500"),
        "some-content_b",
        CommitSHA("f4ec1cf234ecdc6f98beeaea1274fe5c7f90347c"),
        Path("src/domain/service/typescript.ts"),
        location,
        None,
    )

    semantic_chunk_c = SemanticChunk(
        ChunkId("5866ffd0e0d45036cd5930a8d2f24faa4a4f533aa72adcc8201d2b6ca0b3afb5"),
        "some-content",
        CommitSHA("f4ec1cf234ecdc6f98beeaea1274fe5c7f90347c"),
        Path("src/domain/service/typescript.ts"),
        location,
        None,
    )

    assert semantic_chunk_a != semantic_chunk_c
    assert semantic_chunk_b != semantic_chunk_c
    assert semantic_chunk_a == semantic_chunk_b
    assert hash(semantic_chunk_a) == hash(semantic_chunk_b)


def test_rejects_invalid_chunk_id_type() -> None:
    with pytest.raises(TypeError, match="'id' must be a ChunkId instance"):
        SemanticChunk(
            "4368cef0e6dda8c606f5848b5471c6088dbca5412d4dad37e39674e386aab500",
            "some-content",
            CommitSHA("f4ec1cf234ecdc6f98beeaea1274fe5c7f90347c"),
            Path("src/domain/service/typescript.ts"),
            location,
            SymbolId(
                "18482fb146ff52c24fc9cc19712efe9ba852e3427e59d36efff76f20f6d1d4c6"
            ),
        )


def test_rejects_invalid_content_type() -> None:
    with pytest.raises(TypeError, match="'content' must be a string instance"):
        SemanticChunk(
            ChunkId("4368cef0e6dda8c606f5848b5471c6088dbca5412d4dad37e39674e386aab500"),
            None,
            CommitSHA("f4ec1cf234ecdc6f98beeaea1274fe5c7f90347c"),
            Path("src/domain/service/typescript.ts"),
            location,
            SymbolId(
                "18482fb146ff52c24fc9cc19712efe9ba852e3427e59d36efff76f20f6d1d4c6"
            ),
        )


@pytest.mark.parametrize(
    "content",
    [
        " ",
        "",
    ],
)
def test_rejects_invalid_content_value(content: str) -> None:
    with pytest.raises(
        ValueError, match="'content' must be a non-empty and not whitespace-only string"
    ):
        SemanticChunk(
            ChunkId("4368cef0e6dda8c606f5848b5471c6088dbca5412d4dad37e39674e386aab500"),
            content,
            CommitSHA("f4ec1cf234ecdc6f98beeaea1274fe5c7f90347c"),
            Path("src/domain/service/typescript.ts"),
            location,
            SymbolId(
                "18482fb146ff52c24fc9cc19712efe9ba852e3427e59d36efff76f20f6d1d4c6"
            ),
        )


def test_rejects_invalid_commit_sha_type() -> None:
    with pytest.raises(TypeError, match="'commit_sha' must be a CommitSHA instance"):
        SemanticChunk(
            ChunkId("4368cef0e6dda8c606f5848b5471c6088dbca5412d4dad37e39674e386aab500"),
            "some-content",
            "f4ec1cf234ecdc6f98beeaea1274fe5c7f90347c",
            Path("src/domain/service/typescript.ts"),
            location,
            SymbolId(
                "18482fb146ff52c24fc9cc19712efe9ba852e3427e59d36efff76f20f6d1d4c6"
            ),
        )


def test_rejects_invalid_path_type() -> None:
    with pytest.raises(TypeError, match="'path' must be a Path instance"):
        SemanticChunk(
            ChunkId("4368cef0e6dda8c606f5848b5471c6088dbca5412d4dad37e39674e386aab500"),
            "some-content",
            CommitSHA("f4ec1cf234ecdc6f98beeaea1274fe5c7f90347c"),
            "src/domain/service/typescript.ts",
            location,
            SymbolId(
                "18482fb146ff52c24fc9cc19712efe9ba852e3427e59d36efff76f20f6d1d4c6"
            ),
        )


@pytest.mark.parametrize(
    "path",
    [
        Path("/src/domain/test.ts"),
        Path("src/domain/../test.ts"),
    ],
)
def test_rejects_invalid_file_path_value(path: object) -> None:
    with pytest.raises(
        ValueError, match="'path' must be relative and not contain '..'"
    ):
        SemanticChunk(
            ChunkId("4368cef0e6dda8c606f5848b5471c6088dbca5412d4dad37e39674e386aab500"),
            "some-content",
            CommitSHA("f4ec1cf234ecdc6f98beeaea1274fe5c7f90347c"),
            path,
            location,
            SymbolId(
                "18482fb146ff52c24fc9cc19712efe9ba852e3427e59d36efff76f20f6d1d4c6"
            ),
        )


def test_rejects_invalid_location_type() -> None:
    with pytest.raises(TypeError, match="'location' must be a SymbolLocation instance"):
        SemanticChunk(
            ChunkId("4368cef0e6dda8c606f5848b5471c6088dbca5412d4dad37e39674e386aab500"),
            "some-content",
            CommitSHA("f4ec1cf234ecdc6f98beeaea1274fe5c7f90347c"),
            Path("src/domain/service/typescript.ts"),
            None,
            SymbolId(
                "18482fb146ff52c24fc9cc19712efe9ba852e3427e59d36efff76f20f6d1d4c6"
            ),
        )


def test_rejects_invalid_symbol_id_type() -> None:
    with pytest.raises(
        TypeError, match="'symbol_id' must be a SymbolId instance or None"
    ):
        SemanticChunk(
            ChunkId("4368cef0e6dda8c606f5848b5471c6088dbca5412d4dad37e39674e386aab500"),
            "some-content",
            CommitSHA("f4ec1cf234ecdc6f98beeaea1274fe5c7f90347c"),
            Path("src/domain/service/typescript.ts"),
            location,
            "18482fb146ff52c24fc9cc19712efe9ba852e3427e59d36efff76f20f6d1d4c6",
        )
