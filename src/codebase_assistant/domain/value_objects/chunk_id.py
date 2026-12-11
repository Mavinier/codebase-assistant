import re
from dataclasses import dataclass

_SHA256_PATTERN = re.compile(r"[0-9a-f]{64}")


@dataclass(frozen=True)
class ChunkId:
    value: str

    def __post_init__(self) -> None:
        if not isinstance(self.value, str):
            raise TypeError("'value' must be a string instance")

        if not self.value.strip() or not _SHA256_PATTERN.fullmatch(self.value):
            raise ValueError(
                "'value' must be exactly 64 lowercase hexadecimal characters"
            )

    def __str__(self) -> str:
        return self.value
