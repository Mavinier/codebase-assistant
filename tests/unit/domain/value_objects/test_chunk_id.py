# pyright: reportArgumentType=false
# pyright: reportAttributeAccessIssue=false

from dataclasses import FrozenInstanceError

import pytest

from codebase_assistant.domain.value_objects.chunk_id import ChunkId

VALID_HASH = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
OTHER_VALID_HASH = "9567b9f55109b5e1bca2b2a5d131b090d42db90985984b4c82081c38fceab7f3"


def test_valid_sha256_hash() -> None:
    chunk_id = ChunkId(VALID_HASH)
    assert chunk_id.value == VALID_HASH


def test_equal_chunk_ids_are_equal() -> None:
    chunk_id_a = ChunkId(VALID_HASH)
    chunk_id_b = ChunkId(VALID_HASH)

    assert chunk_id_a == chunk_id_b
    assert hash(chunk_id_a) == hash(chunk_id_b)


def test_different_chunk_ids_are_not_equal() -> None:
    chunk_id_a = ChunkId(VALID_HASH)
    chunk_id_b = ChunkId(OTHER_VALID_HASH)

    assert chunk_id_a != chunk_id_b


@pytest.mark.parametrize(
    "value",
    [
        123,
        None,
    ],
)
def test_rejects_invalid_hash_type(value: object) -> None:
    with pytest.raises(TypeError, match="'value' must be a string instance"):
        ChunkId(value)


@pytest.mark.parametrize(
    "value",
    [
        f"{VALID_HASH}eee",  # greater than 64
        "e3b0c44298fc1c149afbf4c8996fb92427ae",  # smaller than 64
        "g" * 64,  # exactly 64, not hexa
        VALID_HASH.upper(),  # exactly 64 hexa, uppercase
        "",
        " ",
    ],
)
def test_rejects_invalid_hash_value(value: str) -> None:
    with pytest.raises(
        ValueError,
        match="'value' must be exactly 64 lowercase hexadecimal characters",
    ):
        ChunkId(value)


def test_chunk_id_is_immutable() -> None:
    chunk_id = ChunkId(VALID_HASH)

    with pytest.raises(FrozenInstanceError):
        chunk_id.value = "a" * 64
