# pyright: reportArgumentType=false
# pyright: reportAttributeAccessIssue=false

import inspect
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest

from codebase_assistant.application.ingestion.semantic_chunker import SemanticChunker
from codebase_assistant.domain.entities.code_symbol import CodeSymbol
from codebase_assistant.domain.entities.semantic_chunk import SemanticChunk
from codebase_assistant.domain.services.chunk_id_generator import ChunkIdGenerator
from codebase_assistant.domain.value_objects.chunk_id import ChunkId
from codebase_assistant.domain.value_objects.commit_sha import CommitSHA
from codebase_assistant.domain.value_objects.symbol_id import SymbolId
from codebase_assistant.domain.value_objects.symbol_kind import SymbolKind
from codebase_assistant.domain.value_objects.symbol_location import SymbolLocation

file_path = Path("src/domain/service/typescript.ts")
commit_sha = CommitSHA("cbda819156a1a5eedad38dc64871b8ca157df994")
symbol_id = SymbolId("18482fb146ff52c24fc9cc19712efe9ba852e3427e59d36efff76f20f6d1d4c6")


class SpyChunkIdGenerator(ChunkIdGenerator):
    def __init__(self, chunk_ids: Sequence[ChunkId]) -> None:
        self._chunk_ids = iter(chunk_ids)
        self.calls: list[dict[str, Any]] = []

    def generate(
        self,
        repository_id: str,
        commit_sha: CommitSHA,
        file_path: Path,
        location: SymbolLocation,
        content: str,
        symbol_id: SymbolId | None,
    ) -> ChunkId:
        self.calls.append(
            {
                "repository_id": repository_id,
                "commit_sha": commit_sha,
                "file_path": file_path,
                "location": location,
                "content": content,
                "symbol_id": symbol_id,
            }
        )
        return next(self._chunk_ids)


def _dedent_str(text: str) -> str:
    return inspect.cleandoc(text).strip("\n")


def _wrap_text(source_code: str) -> bytes:
    return _dedent_str(source_code).encode("utf-8")


def test_constructs_chunk_for_one_symbol() -> None:
    location = SymbolLocation(0, 0, 0, 12)
    code_symbol = CodeSymbol(
        symbol_id,
        "Car",
        SymbolKind.CLASS,
        file_path,
        location,
    )
    source_code = _wrap_text("class Car {}")
    semantic_chunker = SemanticChunker(ChunkIdGenerator())

    result = semantic_chunker.construct(
        "repository-id-1",
        commit_sha,
        file_path,
        source_code,
        [code_symbol],
    )

    assert len(result) == 1
    chunk = result[0]
    assert isinstance(chunk, SemanticChunk)
    assert isinstance(chunk.id, ChunkId)
    assert chunk.content == _dedent_str("class Car {}")
    assert chunk.path == file_path
    assert chunk.commit_sha == commit_sha
    assert chunk.location == location
    assert chunk.symbol_id == symbol_id


def test_constructs_chunk_for_multiline_source() -> None:
    code_symbol = CodeSymbol(
        symbol_id, "Car", SymbolKind.CLASS, file_path, SymbolLocation(0, 2, 0, 1)
    )
    source_code = _wrap_text("""
        class Car {
            make: str
        }
    """)
    semantic_chunker = SemanticChunker(ChunkIdGenerator())

    result = semantic_chunker.construct(
        "repository-id-1",
        commit_sha,
        file_path,
        source_code,
        [code_symbol],
    )

    assert len(result) == 1
    chunk = result[0]
    assert isinstance(chunk, SemanticChunk)
    assert isinstance(chunk.id, ChunkId)
    assert chunk.content == _dedent_str("""
        class Car {
            make: str
        }
    """)
    assert chunk.path == file_path
    assert chunk.commit_sha == commit_sha
    assert chunk.location == SymbolLocation(0, 2, 0, 1)
    assert chunk.symbol_id == symbol_id


def test_constructs_chunk_for_one_symbol_with_non_ascii_text() -> None:
    location = SymbolLocation(0, 0, 17, 29)
    code_symbol = CodeSymbol(
        symbol_id,
        "Car",
        SymbolKind.CLASS,
        file_path,
        location,
    )
    source_code = _wrap_text("const café = 1; class Car {}")
    semantic_chunker = SemanticChunker(ChunkIdGenerator())

    result = semantic_chunker.construct(
        "repository-id-1",
        commit_sha,
        file_path,
        source_code,
        [code_symbol],
    )

    assert len(result) == 1
    chunk = result[0]
    assert isinstance(chunk, SemanticChunk)
    assert isinstance(chunk.id, ChunkId)
    assert chunk.content == _dedent_str("class Car {}")
    assert chunk.path == file_path
    assert chunk.commit_sha == commit_sha
    assert chunk.location == location
    assert chunk.symbol_id == symbol_id


def test_constructs_chunks_for_nested_symbols_in_input_order() -> None:
    inner_symbol_id = SymbolId(
        "ccb5042d1d6636070bdfcd8daf97c67b6313f67222d6bd45e02fb93daf59a683"
    )
    location_outer = SymbolLocation(0, 2, 0, 1)
    location_inner = SymbolLocation(1, 1, 4, 23)
    outer = CodeSymbol(
        symbol_id,
        "outer",
        SymbolKind.FUNCTION,
        file_path,
        location_outer,
    )
    inner = CodeSymbol(
        inner_symbol_id,
        "inner",
        SymbolKind.FUNCTION,
        file_path,
        location_inner,
    )

    source_code = _wrap_text("""
        function outer() {
            function inner() {}
        }
    """)
    semantic_chunker = SemanticChunker(ChunkIdGenerator())

    result = semantic_chunker.construct(
        "repository-id-1",
        commit_sha,
        file_path,
        source_code,
        [outer, inner],
    )

    assert len(result) == 2

    chunk_outer = result[0]
    assert isinstance(chunk_outer, SemanticChunk)
    assert isinstance(chunk_outer.id, ChunkId)
    assert chunk_outer.content == _dedent_str("""
        function outer() {
            function inner() {}
        }
    """)
    assert chunk_outer.path == file_path
    assert chunk_outer.commit_sha == commit_sha
    assert chunk_outer.location == location_outer
    assert chunk_outer.symbol_id == symbol_id

    chunk_inner = result[1]
    assert isinstance(chunk_inner, SemanticChunk)
    assert isinstance(chunk_inner.id, ChunkId)
    assert chunk_inner.content == _dedent_str("""function inner() {}""")
    assert chunk_inner.path == file_path
    assert chunk_inner.commit_sha == commit_sha
    assert chunk_inner.location == location_inner
    assert chunk_inner.symbol_id == inner_symbol_id


def test_constructs_chunk_for_no_symbol() -> None:
    source_code = _wrap_text("class Car {}")
    semantic_chunker = SemanticChunker(ChunkIdGenerator())

    result = semantic_chunker.construct(
        "repository-id-1",
        commit_sha,
        file_path,
        source_code,
        [],
    )

    assert len(result) == 0


@pytest.mark.parametrize(
    ("overrides", "expected_exception", "match_pattern"),
    [
        (
            {"repository_id": None},
            TypeError,
            "'repository_id' must be a string instance",
        ),
        (
            {"repository_id": ""},
            ValueError,
            "'repository_id' must be a non-empty and not whitespace-only string",
        ),
        (
            {"repository_id": " "},
            ValueError,
            "'repository_id' must be a non-empty and not whitespace-only string",
        ),
        ({"commit_sha": ""}, TypeError, "'commit_sha' must be a CommitSHA instance"),
        ({"file_path": " "}, TypeError, "'file_path' must be a Path instance"),
        (
            {"file_path": Path("/src/domain/page.ts")},
            ValueError,
            "'file_path' must be relative and not contain '..'",
        ),
        (
            {"file_path": Path("src/../domain/page.ts")},
            ValueError,
            "'file_path' must be relative and not contain '..'",
        ),
        (
            {"source_code": "invalid symbol location"},
            TypeError,
            "'source_code' must be a bytes instance",
        ),
        ({"symbols": None}, TypeError, "'symbols' must be a Sequence of CodeSymbol"),
    ],
    ids=[
        "none_repository_id",
        "empty_repository_id",
        "whitespace_repository_id",
        "invalid_commit_sha_type",
        "invalid_file_path_type",
        "absolute_path",
        "invalid_path_value",
        "invalid_source_code_type",
        "invalid_symbols_type",
    ],
)
def test_rejects_invalid_types_and_values(
    overrides: dict[str, object],
    expected_exception: type[Exception],
    match_pattern: str | None,
) -> None:
    semantic_chunker = SemanticChunker(ChunkIdGenerator())
    location = SymbolLocation(0, 0, 0, 12)
    code_symbol = CodeSymbol(
        symbol_id,
        "Car",
        SymbolKind.CLASS,
        file_path,
        location,
    )
    base_params: dict[str, object] = {
        "repository_id": "repository-id-1",
        "commit_sha": CommitSHA("cbda819156a1a5eedad38dc64871b8ca157df994"),
        "file_path": Path("src/domain/service/typescript.ts"),
        "source_code": _wrap_text("class Car {}"),
        "symbols": [code_symbol],
    }
    with pytest.raises(expected_exception, match=match_pattern):
        semantic_chunker.construct(**(base_params | overrides))


def test_construct_delegates_to_chunk_id_generator() -> None:
    expected_id_a = ChunkId("a" * 64)
    expected_id_b = ChunkId("b" * 64)
    spy_generator = SpyChunkIdGenerator([expected_id_a, expected_id_b])
    semantic_chunker = SemanticChunker(spy_generator)
    symbol_id_b = SymbolId(
        "ccb5042d1d6636070bdfcd8daf97c67b6313f67222d6bd45e02fb93daf59a683"
    )

    location_a = SymbolLocation(0, 0, 0, 12)
    code_symbol_a = CodeSymbol(
        symbol_id,
        "Car",
        SymbolKind.CLASS,
        file_path,
        location_a,
    )

    location_b = SymbolLocation(1, 1, 0, 13)
    code_symbol_b = CodeSymbol(
        symbol_id_b,
        "Bike",
        SymbolKind.CLASS,
        file_path,
        location_b,
    )

    source_code = _wrap_text("""
    class Car {}
    class Bike {}
    """)

    result = semantic_chunker.construct(
        "repository-id-1",
        commit_sha,
        file_path,
        source_code,
        [code_symbol_a, code_symbol_b],
    )

    assert len(result) == 2
    assert result[0].id == expected_id_a
    assert result[1].id == expected_id_b
    assert len(spy_generator.calls) == 2
    assert spy_generator.calls[0] == {
        "repository_id": "repository-id-1",
        "commit_sha": commit_sha,
        "file_path": file_path,
        "location": location_a,
        "content": "class Car {}",
        "symbol_id": symbol_id,
    }
    assert spy_generator.calls[1] == {
        "repository_id": "repository-id-1",
        "commit_sha": commit_sha,
        "file_path": file_path,
        "location": location_b,
        "content": "class Bike {}",
        "symbol_id": symbol_id_b,
    }


def test_rejects_non_code_symbol_item() -> None:
    source_code = _wrap_text("class Car {}")
    semantic_chunker = SemanticChunker(ChunkIdGenerator())

    with pytest.raises(TypeError):
        semantic_chunker.construct(
            "repository-id-1",
            commit_sha,
            file_path,
            source_code,
            [object()],
        )


def test_rejects_path_mismatch() -> None:
    source_code = _wrap_text("class Car {}")
    location = SymbolLocation(0, 0, 0, 12)
    semantic_chunker = SemanticChunker(ChunkIdGenerator())
    code_symbol = CodeSymbol(
        symbol_id,
        "Car",
        SymbolKind.CLASS,
        Path("src/different_path/test.ts"),
        location,
    )

    with pytest.raises(
        ValueError, match=f"{code_symbol.path} must be equal to {file_path}"
    ):
        semantic_chunker.construct(
            "repository-id-1",
            commit_sha,
            file_path,
            source_code,
            [code_symbol],
        )


@pytest.mark.parametrize(
    "location", [SymbolLocation(0, 0, 0, 14), SymbolLocation(0, 1, 0, 12)]
)
def test_rejects_out_of_bounds_location(location: SymbolLocation) -> None:
    source_code = _wrap_text("class Car {}")
    semantic_chunker = SemanticChunker(ChunkIdGenerator())
    code_symbol = CodeSymbol(
        symbol_id,
        "Car",
        SymbolKind.CLASS,
        file_path,
        location,
    )

    with pytest.raises(ValueError):
        semantic_chunker.construct(
            "repository-id-1",
            commit_sha,
            file_path,
            source_code,
            [code_symbol],
        )


def test_rejects_symbol_location_that_splits_utf8_character() -> None:
    source_code = _wrap_text("é")
    location = SymbolLocation(0, 0, 0, 1)
    semantic_chunker = SemanticChunker(ChunkIdGenerator())
    code_symbol = CodeSymbol(
        symbol_id,
        "Car",
        SymbolKind.CLASS,
        file_path,
        location,
    )

    with pytest.raises(
        ValueError, match="The symbol location is not a valid utf-8 chunk"
    ):
        semantic_chunker.construct(
            "repository-id-1",
            commit_sha,
            file_path,
            source_code,
            [code_symbol],
        )
