# pyright: reportArgumentType=false
# pyright: reportAttributeAccessIssue=false

from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from codebase_assistant.domain.value_objects.module_dependency import ModuleDependency
from codebase_assistant.domain.value_objects.symbol_location import SymbolLocation


def test_valid_module_dependency() -> None:
    location = SymbolLocation(1, 1, 2, 5)
    module_dependency = ModuleDependency(
        Path("src/domain/sourcePath.ts"),
        Path("src/domain/targetPath.ts"),
        "../shared/module",
        location,
    )

    assert isinstance(module_dependency, ModuleDependency)
    assert module_dependency.source_path == Path("src/domain/sourcePath.ts")
    assert module_dependency.target_path == Path("src/domain/targetPath.ts")
    assert module_dependency.module_specifier == "../shared/module"
    assert module_dependency.location == SymbolLocation(1, 1, 2, 5)


def test_valid_module_dependencies_are_equal() -> None:
    location = SymbolLocation(1, 1, 2, 5)
    module_dependency_a = ModuleDependency(
        Path("src/domain/sourcePath.ts"),
        Path("src/domain/targetPath.ts"),
        "../shared/module",
        location,
    )
    module_dependency_b = ModuleDependency(
        Path("src/domain/sourcePath.ts"),
        Path("src/domain/targetPath.ts"),
        "../shared/module",
        location,
    )
    module_dependency_c = ModuleDependency(
        Path("src/infra/sourcePath.ts"),
        Path("src/infra/targetPath.ts"),
        "..shared/infra/module",
        location,
    )

    assert module_dependency_a == module_dependency_b
    assert hash(module_dependency_a) == hash(module_dependency_b)
    assert module_dependency_a != module_dependency_c
    assert module_dependency_b != module_dependency_c


def test_valid_module_dependency_is_immutable() -> None:
    location = SymbolLocation(1, 1, 2, 5)
    module_dependency = ModuleDependency(
        Path("src/domain/sourcePath.ts"),
        Path("src/domain/targetPath.ts"),
        "../shared/module",
        location,
    )

    with pytest.raises(FrozenInstanceError):
        module_dependency.module_specifier = "..shared/infra/module"


@pytest.mark.parametrize(
    ("source_path", "target_path"), [(123, " "), ("", 123), (" ", "")]
)
def test_rejects_invalid_source_and_target_path_type(
    source_path: object, target_path: object
) -> None:
    location = SymbolLocation(1, 1, 2, 5)
    with pytest.raises(
        TypeError, match="'source_path' and 'target_path' must be a Path instance"
    ):
        ModuleDependency(source_path, target_path, "./module", location)


@pytest.mark.parametrize(
    ("source_path", "target_path"),
    [
        (Path("/src/domain/test.ts"), Path("src/domain/test.ts")),
        (Path("/src/../domain/test.ts"), Path("src/domain/test.ts")),
        (Path("src/domain/test.ts"), Path("/src/domain/test.ts")),
        (Path("src/domain/test.ts"), Path("src/../domain/test.ts")),
    ],
)
def test_rejects_invalid_source_and_target_path_value(
    source_path: object, target_path: object
) -> None:
    location = SymbolLocation(1, 1, 2, 5)
    with pytest.raises(ValueError):
        ModuleDependency(source_path, target_path, "./module", location)


@pytest.mark.parametrize(
    "module_specifier",
    [134, 1.23, None, True],
)
def test_rejects_invalid_module_specifier_type(module_specifier: object) -> None:
    location = SymbolLocation(1, 1, 2, 5)

    with pytest.raises(
        TypeError,
        match="'module_specifier' must be a string instance",
    ):
        ModuleDependency(
            Path("src/domain/service/typescript.ts"),
            Path("src/domain/some_module/typescript.ts"),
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
        ModuleDependency(
            Path("src/domain/service/typescript.ts"),
            Path("src/domain/some_module/typescript.ts"),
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
        ModuleDependency(
            Path("src/domain/service/typescript.ts"),
            Path("src/domain/some_module/typescript.ts"),
            "./module",
            location,
        )
