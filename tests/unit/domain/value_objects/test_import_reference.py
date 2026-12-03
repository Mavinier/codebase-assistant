# pyright: reportArgumentType=false
# pyright: reportAttributeAccessIssue=false

from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from codebase_assistant.domain.value_objects.import_reference import ImportReference
from codebase_assistant.domain.value_objects.symbol_location import SymbolLocation


def test_valid_import_reference() -> None:
    location = SymbolLocation(1, 1, 2, 5)
    import_reference = ImportReference(
        Path("src/domain/service/typescript.ts"), "../shared/module", location
    )

    assert isinstance(import_reference, ImportReference)
    assert import_reference.file_path == Path("src/domain/service/typescript.ts")
    assert import_reference.module_specifier == "../shared/module"
    assert import_reference.location == SymbolLocation(1, 1, 2, 5)


def test_valid_import_references_are_equal() -> None:
    location = SymbolLocation(1, 1, 2, 5)
    import_reference_a = ImportReference(
        Path("src/domain/service/typescript.ts"), "./module", location
    )

    import_reference_b = ImportReference(
        Path("src/domain/service/typescript.ts"), "./module", location
    )

    import_reference_c = ImportReference(
        Path("src/domain/service/test.ts"), "./module/files", location
    )

    assert import_reference_a == import_reference_b
    assert hash(import_reference_a) == hash(import_reference_b)
    assert import_reference_a != import_reference_c
    assert import_reference_b != import_reference_c


def test_valid_import_reference_is_immutable() -> None:
    location = SymbolLocation(1, 1, 2, 5)
    import_reference = ImportReference(
        Path("src/domain/service/typescript.ts"), "./module", location
    )

    with pytest.raises(FrozenInstanceError):
        import_reference.location = SymbolLocation(2, 5, 2, 6)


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
        ImportReference(
            file_path,
            "./module",
            location,
        )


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
        ImportReference(
            file_path,
            "./module",
            location,
        )


@pytest.mark.parametrize(
    "module_specifier",
    [134, 1.23, None, True],
)
def test_rejects_invalid_module_specifier(module_specifier: object) -> None:
    location = SymbolLocation(1, 1, 2, 5)

    with pytest.raises(
        TypeError,
        match="'module_specifier' must be a string instance",
    ):
        ImportReference(
            Path("src/domain/service/typescript.ts"),
            module_specifier,
            location,
        )


@pytest.mark.parametrize(
    "module_specifier",
    [
        "",
        " ",
    ],
)
def test_rejects_invalid_module_specifier_value(module_specifier: object) -> None:
    location = SymbolLocation(1, 1, 2, 5)

    with pytest.raises(
        ValueError,
        match="'module_specifier' must be a non-empty and not whitespace-only string",
    ):
        ImportReference(
            Path("src/domain/service/typescript.ts"),
            module_specifier,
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
        ImportReference(
            Path("src/domain/service/typescript.ts"),
            "./module",
            location,
        )
