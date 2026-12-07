# pyright: reportArgumentType=false
# pyright: reportAttributeAccessIssue=false

from pathlib import Path

import pytest

from codebase_assistant.domain.value_objects.import_reference import ImportReference
from codebase_assistant.domain.value_objects.symbol_location import SymbolLocation
from codebase_assistant.infrastructure.resolvers.module_resolver import ModuleResolver


def test_module_resolver() -> None:
    resolver = ModuleResolver()
    location = SymbolLocation(1, 1, 2, 5)
    import_reference = ImportReference(
        Path("src/features/page.ts"), "./button", location
    )
    repository_files = [
        Path("src/features/page.ts"),
        Path("src/features/button.ts"),
    ]

    result = resolver.resolve(import_reference, repository_files)

    assert result == Path("src/features/button.ts")


def test_module_specifier_with_explicit_extension() -> None:
    resolver = ModuleResolver()
    location = SymbolLocation(1, 1, 2, 5)
    import_reference = ImportReference(
        Path("src/features/page.ts"), "./button.ts", location
    )
    repository_files = [
        Path("src/features/page.ts"),
        Path("src/features/button.ts"),
    ]

    result = resolver.resolve(import_reference, repository_files)

    assert result == Path("src/features/button.ts")


@pytest.mark.parametrize(
    "target_path",
    [
        Path("src/features/button.ts"),
        Path("src/features/button.tsx"),
        Path("src/features/button.js"),
        Path("src/features/button.jsx"),
    ],
)
def test_resolves_extensionless_specifier(target_path: Path) -> None:
    resolver = ModuleResolver()
    location = SymbolLocation(1, 1, 2, 5)
    import_reference = ImportReference(
        Path("src/features/page.ts"),
        "./button",
        location,
    )

    repository_files = [Path("src/features/page.ts"), target_path]

    result = resolver.resolve(import_reference, repository_files)

    assert result == target_path


def test_resolves_index_files() -> None:
    resolver = ModuleResolver()
    location = SymbolLocation(1, 1, 2, 5)
    import_reference = ImportReference(
        Path("src/features/page.ts"), "./components", location
    )
    result = resolver.resolve(
        import_reference, [Path("src/features/components/index.ts")]
    )

    assert result == Path("src/features/components/index.ts")


def test_resolves_parent_relative_path_files() -> None:
    resolver = ModuleResolver()
    location = SymbolLocation(1, 1, 2, 5)
    import_reference = ImportReference(
        Path("src/features/page.ts"), "../shared/util", location
    )
    result = resolver.resolve(import_reference, [Path("src/shared/util.ts")])

    assert result == Path("src/shared/util.ts")


def test_returns_none_when_path_escapes_repository() -> None:
    resolver = ModuleResolver()
    location = SymbolLocation(1, 1, 2, 5)
    import_reference = ImportReference(Path("src/page.ts"), "../../outside", location)
    result = resolver.resolve(import_reference, [Path("outside.ts")])

    assert result is None


def test_returns_none_for_package_specifier() -> None:
    resolver = ModuleResolver()
    location = SymbolLocation(1, 1, 2, 5)
    import_reference = ImportReference(Path("src/features/page.ts"), "react", location)
    result = resolver.resolve(import_reference, [Path("src/features/page.ts")])

    assert result is None


def test_returns_none_for_path_alias() -> None:
    resolver = ModuleResolver()
    location = SymbolLocation(1, 1, 2, 5)
    import_reference = ImportReference(
        Path("src/features/page.ts"), "@/components/Button", location
    )
    result = resolver.resolve(import_reference, [Path("src/components/Button.ts")])

    assert result is None


def test_returns_none_without_candidate() -> None:
    resolver = ModuleResolver()
    location = SymbolLocation(1, 1, 2, 5)

    import_reference = ImportReference(
        Path("src/features/page.ts"), "./missing", location
    )

    repository_files = [Path("src/features/page.ts"), Path("src/features/other.ts")]

    result = resolver.resolve(import_reference, repository_files)

    assert result is None


def test_returns_none_with_ambiguous_candidates() -> None:
    resolver = ModuleResolver()
    location = SymbolLocation(1, 1, 2, 5)

    import_reference = ImportReference(
        Path("src/features/page.ts"), "./button", location
    )

    repository_files = [Path("src/features/button.ts"), Path("src/features/button.tsx")]

    result = resolver.resolve(import_reference, repository_files)

    assert result is None


def test_returns_none_with_empty_inventory() -> None:
    resolver = ModuleResolver()
    location = SymbolLocation(1, 1, 2, 5)
    import_reference = ImportReference(
        Path("src/features/page.ts"), "../button", location
    )
    result = resolver.resolve(import_reference, [])

    assert result is None


def test_rejects_invalid_import_reference_type() -> None:
    resolver = ModuleResolver()
    repository_files = [
        Path("src/features/page.ts"),
        Path("src/features/button.ts"),
    ]

    with pytest.raises(
        TypeError, match="'import_reference' must be an ImportReference instance"
    ):
        resolver.resolve("import_reference", repository_files)


def test_rejects_invalid_repository_files_type() -> None:
    resolver = ModuleResolver()
    location = SymbolLocation(1, 1, 2, 5)
    import_reference = ImportReference(
        Path("src/features/page.ts"), "./button", location
    )

    with pytest.raises(TypeError):
        resolver.resolve(import_reference, ["src/page.ts"])


@pytest.mark.parametrize(
    "repository_file",
    [
        Path("/src/domain/test.ts"),
        Path("src/../domain/test.ts"),
    ],
)
def test_rejects_invalid_repository_file_value(repository_file: Path) -> None:
    resolver = ModuleResolver()
    location = SymbolLocation(1, 1, 2, 5)
    import_reference = ImportReference(
        Path("src/features/page.ts"), "./button", location
    )

    with pytest.raises(ValueError):
        resolver.resolve(import_reference, [repository_file])
