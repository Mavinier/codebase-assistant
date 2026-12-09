from pathlib import Path

from codebase_assistant.domain.interfaces.module_resolver import ModuleResolverProtocol
from codebase_assistant.domain.value_objects.import_reference import ImportReference
from codebase_assistant.domain.value_objects.module_dependency import ModuleDependency


class DependencyGraphBuilder:
    def __init__(self, resolver: ModuleResolverProtocol):
        self.resolver = resolver

    def build(
        self, import_references: list[ImportReference], repository_files: list[Path]
    ) -> list[ModuleDependency]:
        dependencies: list[ModuleDependency] = []

        for reference in import_references:
            if not isinstance(reference, ImportReference):
                raise TypeError(
                    f"{reference} in 'import_reference' must be "
                    "an ImportReference instance"
                )
            result = self.resolver.resolve(reference, repository_files)

            if result is not None:
                dependency = ModuleDependency(
                    reference.file_path,
                    result,
                    reference.module_specifier,
                    reference.location,
                )
                dependencies.append(dependency)

        return dependencies
