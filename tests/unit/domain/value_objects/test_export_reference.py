# pyright: reportArgumentType=false
# pyright: reportAttributeAccessIssue=false

from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from codebase_assistant.domain.value_objects.export_reference import ExportReference
from codebase_assistant.domain.value_objects.symbol_location import SymbolLocation


def test_valid_export_reference() -> None:
    location = SymbolLocation(1, 1, 2, 5)
    export_reference = ExportReference(
        Path("src/domain/service/typescript.ts"),
        "internal_name",
        "public_name",
        location,
    )

    assert isinstance(export_reference, ExportReference)
    assert export_reference.file_path == Path("src/domain/service/typescript.ts")
    assert export_reference.local_name == "internal_name"
    assert export_reference.exported_name == "public_name"
    assert export_reference.location == location


def test_valid_exports_references_are_equal() -> None:
    location = SymbolLocation(1, 1, 2, 5)
    export_reference_a = ExportReference(
        Path("src/domain/service/typescript.ts"),
        "internal_name",
        "public_name",
        location,
    )

    export_reference_b = ExportReference(
        Path("src/domain/service/typescript.ts"),
        "internal_name",
        "public_name",
        location,
    )

    export_reference_c = ExportReference(
        Path("src/domain/value_objects/typescript.ts"),
        "some_internal_name",
        "some_public_name",
        location,
    )

    assert export_reference_a == export_reference_b
    assert hash(export_reference_a) == hash(export_reference_b)
    assert export_reference_a != export_reference_c
    assert export_reference_b != export_reference_c


def test_valid_export_reference_is_immutable() -> None:
    location = SymbolLocation(1, 1, 2, 5)
    export_reference = ExportReference(
        Path("src/domain/service/typescript.ts"),
        "internal_name",
        "public_name",
        location,
    )

    with pytest.raises(FrozenInstanceError):
        export_reference.location = SymbolLocation(2, 5, 2, 6)


@pytest.mark.parametrize(
    "file_path",
    [
        1234,
        "",
        " ",
    ],
)
def test_rejects_invalid_file_path(file_path: object) -> None:
    location = SymbolLocation(1, 1, 2, 5)
    with pytest.raises(
        TypeError,
        match="'file_path' must be a Path instance",
    ):
        ExportReference(file_path, "internal_name", "public_name", location)


@pytest.mark.parametrize(
    "file_path",
    [
        Path("/src/domain/test.ts"),
        Path("src/domain/../test.ts"),
    ],
)
def test_rejects_invalid_file_path_value(file_path: object) -> None:
    location = SymbolLocation(1, 1, 2, 5)

    with pytest.raises(
        ValueError,
        match="'file_path' must be relative and not contain '..'",
    ):
        ExportReference(file_path, "internal_name", "public_name", location)


@pytest.mark.parametrize(
    ("local_name", "exported_name"),
    [
        (123, "public_name"),
        ("internal_name", 1.23),
        (True, "public_export"),
        ("internal_name", False),
    ],
)
def test_rejects_invalid_local_name_and_exported_name_value(
    local_name: object, exported_name: object
) -> None:
    location = SymbolLocation(1, 1, 2, 5)

    with pytest.raises(
        TypeError,
        match="'local_name' and 'exported_name' must be a string instance",
    ):
        ExportReference(
            Path("src/domain/service/typescript.ts"),
            local_name,
            exported_name,
            location,
        )


@pytest.mark.parametrize(
    "location",
    [
        1234,
        "",
        " ",
    ],
)
def test_rejects_invalid_location(location: object) -> None:
    with pytest.raises(
        TypeError,
        match="'location' must be a SymbolLocation instance",
    ):
        ExportReference(
            Path("src/domain/service/typescript.ts"),
            "internal_name",
            "public_name",
            location,
        )
