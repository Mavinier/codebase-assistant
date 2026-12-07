import posixpath
from collections.abc import Collection
from pathlib import Path

from codebase_assistant.domain.interfaces.module_resolver import ModuleResolverProtocol
from codebase_assistant.domain.value_objects.import_reference import ImportReference
from codebase_assistant.domain.value_objects.source_format import SourceFormat


class ModuleResolver(ModuleResolverProtocol):
    def resolve(
        self, import_reference: ImportReference, repository_files: Collection[Path]
    ) -> Path | None:

        if not isinstance(import_reference, ImportReference):
            raise TypeError("'import_reference' must be an ImportReference instance")

        for file in repository_files:
            if not isinstance(file, Path):
                raise TypeError(f"{file} in 'repository_files' must be a Path instance")
            if file.is_absolute() or ".." in file.parts:
                raise ValueError(
                    f"{file} in 'repository_files' must be relative "
                    "and not contain '..'"
                )

        if not import_reference.module_specifier.startswith(
            "./"
        ) and not import_reference.module_specifier.startswith("../"):
            return None

        normalized_string = posixpath.normpath(
            posixpath.join(
                import_reference.file_path.parent.as_posix(),
                import_reference.module_specifier,
            )
        )

        if (
            normalized_string == "."
            or normalized_string == ".."
            or normalized_string.startswith("../")
        ):
            return None

        base_path = Path(normalized_string)

        candidates = {base_path}

        if base_path.suffix not in SourceFormat:
            for ext in SourceFormat:
                candidates.add(Path(f"{base_path.as_posix()}{ext}"))
                candidates.add(base_path / f"index{ext}")

        restult = candidates.intersection(repository_files)

        return next(iter(restult)) if len(restult) == 1 else None
