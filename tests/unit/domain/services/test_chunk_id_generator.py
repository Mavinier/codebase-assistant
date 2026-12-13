# pyright: reportArgumentType=false
# pyright: reportAttributeAccessIssue=false

import re
from pathlib import Path

import pytest

from codebase_assistant.domain.services.chunk_id_generator import ChunkIdGenerator
from codebase_assistant.domain.value_objects.chunk_id import ChunkId
from codebase_assistant.domain.value_objects.commit_sha import CommitSHA
from codebase_assistant.domain.value_objects.symbol_id import SymbolId
from codebase_assistant.domain.value_objects.symbol_location import SymbolLocation

location = SymbolLocation(1, 1, 2, 5)


def test_generate_valid_chunk_id() -> None:
    chunk_id_generator = ChunkIdGenerator()
    missing_file_path = Path("missing-fixtures/chunk.ts")

    assert not missing_file_path.exists()

    result = chunk_id_generator.generate(
        "repository-id-1",
        CommitSHA("cbda819156a1a5eedad38dc64871b8ca157df994"),
        missing_file_path,
        location,
        "some-content",
        SymbolId("6d871e7ca6fbe70417b5c641b7f7f091b87e459336c233bc8e5a236cabcda728"),
    )

    assert isinstance(result, ChunkId)
    assert re.fullmatch(r"[0-9a-f]{64}", result.value) is not None


def test_generate_valid_chunk_id_with_symbol_id_none() -> None:
    chunk_id_generator = ChunkIdGenerator()
    result = chunk_id_generator.generate(
        "repository-id-1",
        CommitSHA("cbda819156a1a5eedad38dc64871b8ca157df994"),
        Path("src/domain/service/typescript.ts"),
        location,
        "some-content",
        None,
    )

    assert isinstance(result, ChunkId)
    assert re.fullmatch(r"[0-9a-f]{64}", result.value) is not None


def test_generate_deterministic() -> None:
    chunk_id_generator = ChunkIdGenerator()
    result = chunk_id_generator.generate(
        "repository-id-1",
        CommitSHA("cbda819156a1a5eedad38dc64871b8ca157df994"),
        Path("src/domain/service/typescript.ts"),
        location,
        "some-content",
        SymbolId("6d871e7ca6fbe70417b5c641b7f7f091b87e459336c233bc8e5a236cabcda728"),
    )

    regenerated = chunk_id_generator.generate(
        "repository-id-1",
        CommitSHA("cbda819156a1a5eedad38dc64871b8ca157df994"),
        Path("src/domain/service/typescript.ts"),
        location,
        "some-content",
        SymbolId("6d871e7ca6fbe70417b5c641b7f7f091b87e459336c233bc8e5a236cabcda728"),
    )

    assert isinstance(result, ChunkId)
    assert result == regenerated
    assert re.fullmatch(r"[0-9a-f]{64}", result.value) is not None
    assert re.fullmatch(r"[0-9a-f]{64}", regenerated.value) is not None


@pytest.mark.parametrize(
    "overrides",
    [
        {"repository_id": "repository-id-changed"},
        {
            "commit_sha": CommitSHA("cbda819156a1a5eedad38dc64871b8ca157df991"),
        },
        {
            "file_path": Path("src/domain/service/page.ts"),
        },
        {"location": SymbolLocation(2, 2, 4, 10)},
        {"content": "new-content"},
        {
            "symbol_id": SymbolId(
                "6d871e7ca6fbe70417b5c641b7f7f091b87e459336c233bc8e5a236cabcda720"
            ),
        },
    ],
    ids=[
        "repository_id_changed",
        "commit_sha_changed",
        "path_changed",
        "location_changed",
        "content_changed",
        "symbol_id_changed",
    ],
)
def test_generate_different_ids(overrides: dict[str, object]) -> None:
    chunk_id_generator = ChunkIdGenerator()
    base_params: dict[str, object] = {
        "repository_id": "repository-id-1",
        "commit_sha": CommitSHA("cbda819156a1a5eedad38dc64871b8ca157df994"),
        "file_path": Path("src/domain/service/typescript.ts"),
        "location": location,
        "content": "some-content",
        "symbol_id": SymbolId(
            "6d871e7ca6fbe70417b5c641b7f7f091b87e459336c233bc8e5a236cabcda728"
        ),
    }

    chunk_id = chunk_id_generator.generate(**base_params)
    regenerated_chunk_id = chunk_id_generator.generate(**(base_params | overrides))

    assert chunk_id != regenerated_chunk_id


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
            {"location": "invalid symbol location"},
            TypeError,
            "'location' must be a SymbolLocation instance",
        ),
        ({"content": None}, TypeError, "'content' must be a string instance"),
        (
            {"content": ""},
            ValueError,
            "'content' must be a non-empty and not whitespace-only string",
        ),
        (
            {"content": " "},
            ValueError,
            "'content' must be a non-empty and not whitespace-only string",
        ),
        (
            {"symbol_id": " "},
            TypeError,
            "'symbol_id' must be a SymbolId instance or None",
        ),
    ],
    ids=[
        "none_repository_id",
        "empty_repository_id",
        "whitespace_repository_id",
        "invalid_commit_sha_type",
        "invalid_file_path_type",
        "absolute_path",
        "invalid_path_value",
        "invalid_symbol_location",
        "none_content",
        "empty_content",
        "whitespace_content",
        "invalid_symbol_id_type",
    ],
)
def test_rejects_invalid_types_and_values(
    overrides: dict[str, object],
    expected_exception: type[Exception],
    match_pattern: str | None,
) -> None:
    chunk_id_generator = ChunkIdGenerator()
    base_params: dict[str, object] = {
        "repository_id": "repository-id-1",
        "commit_sha": CommitSHA("cbda819156a1a5eedad38dc64871b8ca157df994"),
        "file_path": Path("src/domain/service/typescript.ts"),
        "location": location,
        "content": "some-content",
        "symbol_id": SymbolId(
            "6d871e7ca6fbe70417b5c641b7f7f091b87e459336c233bc8e5a236cabcda728"
        ),
    }
    with pytest.raises(expected_exception, match=match_pattern):
        chunk_id_generator.generate(**(base_params | overrides))
