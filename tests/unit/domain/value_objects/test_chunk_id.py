# pyright: reportArgumentType=false
# pyright: reportAttributeAccessIssue=false

from dataclasses import FrozenInstanceError

import pytest

from codebase_assistant.domain.value_objects.chunk_id import ChunkId


def test_valid_sha256_hash() -> None:
    VALID_HASH = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    chunk_id = ChunkId(VALID_HASH)
    assert chunk_id.value == VALID_HASH


def test_chunk_id_are_equal() -> None:
    VALID_HASH = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    chunk_id_a = ChunkId(VALID_HASH)
    chunk_id_b = ChunkId(VALID_HASH)
    assert chunk_id_a == chunk_id_b
    assert hash(chunk_id_a) == hash(chunk_id_b)


@pytest.mark.parametrize(
    "value",
    [
        123,
        None,
    ],
)
def test_rejects_invalid_hash_type(value: object) -> None:
    with pytest.raises(TypeError, match="'value' must be a string instance"):
        (ChunkId(value))


@pytest.mark.parametrize(
    "value",
    [
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855eee",
        "gggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggg"
        "e3b0c44298fc1c149afbf4c8996fb92427ae",
        "11F937858AE37BF488E6098E21E489D7BCDF66AA4B422A38D73DD14EAA61564B",
        "",
        " "
    ],
)
def test_rejects_invalid_hash_value(value: object) -> None:
    with pytest.raises(
        ValueError,
        match="'value' must be exactly 64 lowercase hexadecimal characters",
    ):
        (ChunkId(value))


def test_chunk_id_is_immutable() -> None:
    VALID_HASH = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    chunk_id = ChunkId(VALID_HASH)

    with pytest.raises(FrozenInstanceError):
        chunk_id.value = "a" * 64
