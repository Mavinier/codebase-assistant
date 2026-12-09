# pyright: reportArgumentType=false
# pyright: reportAttributeAccessIssue=false

from collections.abc import Collection
from pathlib import Path

import pytest

from codebase_assistant.application.ingestion.dependency_graph_builder import (
    DependencyGraphBuilder,
)
from codebase_assistant.domain.value_objects.import_reference import ImportReference
from codebase_assistant.domain.value_objects.module_dependency import ModuleDependency
from codebase_assistant.domain.value_objects.symbol_location import SymbolLocation


class StubModuleResolver:
    def __init__(
        self, resolved_path: Path | None = Path("src/features/button.ts")
    ) -> None:
        self.resolved_path = resolved_path

    def resolve(
        self, import_reference: ImportReference, repository_files: Collection[Path]
    ) -> Path | None:
        return self.resolved_path


@pytest.fixture
def resolver() -> StubModuleResolver:
    return StubModuleResolver()


def test_valid_dependency_graph_builder(resolver: StubModuleResolver) -> None:
    dependency_grap_builder = DependencyGraphBuilder(resolver)
    location = SymbolLocation(1, 1, 2, 5)
    import_reference = ImportReference(
        Path("src/features/page.ts"), "./button", location
    )
    repository_files = [
        Path("src/features/page.ts"),
        Path("src/features/button.ts"),
    ]
    graph = dependency_grap_builder.build([import_reference], repository_files)

    assert len(graph) == 1
    assert isinstance(graph[0], ModuleDependency)
    assert graph[0].source_path == Path("src/features/page.ts")
    assert graph[0].target_path == Path("src/features/button.ts")
    assert graph[0].module_specifier == "./button"
    assert graph[0].location == SymbolLocation(1, 1, 2, 5)


def test_rejects_invalid_import_reference_type(resolver: StubModuleResolver) -> None:
    dependency_grap_builder = DependencyGraphBuilder(resolver)
    repository_files = [
        Path("src/features/page.ts"),
        Path("src/features/button.ts"),
    ]
    with pytest.raises(TypeError):
        dependency_grap_builder.build([object()], repository_files)


def test_not_resolved_path() -> None:
    resolver_not_found = StubModuleResolver(resolved_path=None)
    dependency_grap_builder = DependencyGraphBuilder(resolver_not_found)
    location = SymbolLocation(1, 1, 2, 5)
    import_reference = ImportReference(
        Path("src/features/page.ts"), "./button", location
    )
    repository_files = [
        Path("src/features/page.ts"),
        Path("src/features/button.ts"),
    ]

    graph = dependency_grap_builder.build([import_reference], repository_files)

    assert len(graph) == 0


def test_preserves_import_order(resolver: StubModuleResolver) -> None:
    dependency_grap_builder = DependencyGraphBuilder(resolver)
    location_a = SymbolLocation(1, 1, 2, 5)
    location_b = SymbolLocation(2, 2, 2, 6)
    import_reference_a = ImportReference(
        Path("src/features/page.ts"), "./button", location_a
    )
    import_reference_b = ImportReference(
        Path("src/features/detailsPage.ts"), "./button", location_b
    )
    repository_files = [
        Path("src/features/page.ts"),
        Path("src/features/detailsPage.ts"),
        Path("src/features/button.ts"),
    ]
    graph = dependency_grap_builder.build(
        [import_reference_a, import_reference_b], repository_files
    )

    assert len(graph) == 2
    assert isinstance(graph[0], ModuleDependency)
    assert graph[0].source_path == Path("src/features/page.ts")
    assert graph[0].target_path == Path("src/features/button.ts")
    assert graph[0].module_specifier == "./button"
    assert graph[0].location == SymbolLocation(1, 1, 2, 5)
    assert graph[1].source_path == Path("src/features/detailsPage.ts")
    assert graph[1].target_path == Path("src/features/button.ts")
    assert graph[1].module_specifier == "./button"
    assert graph[1].location == SymbolLocation(2, 2, 2, 6)


def test_preserves_repeated_import_declarations(
    resolver: StubModuleResolver,
) -> None:
    dependency_grap_builder = DependencyGraphBuilder(resolver)
    location_a = SymbolLocation(1, 1, 2, 5)
    location_b = SymbolLocation(2, 2, 2, 5)
    import_reference_a = ImportReference(
        Path("src/features/page.ts"), "./button", location_a
    )
    import_reference_b = ImportReference(
        Path("src/features/page.ts"), "./button", location_b
    )
    repository_files = [
        Path("src/features/page.ts"),
        Path("src/features/button.ts"),
    ]
    graph = dependency_grap_builder.build(
        [import_reference_a, import_reference_b], repository_files
    )

    assert len(graph) == 2
    assert graph[0].location == SymbolLocation(1, 1, 2, 5)
    assert graph[0].source_path == Path("src/features/page.ts")
    assert graph[1].source_path == Path("src/features/page.ts")
    assert graph[1].location == SymbolLocation(2, 2, 2, 5)
