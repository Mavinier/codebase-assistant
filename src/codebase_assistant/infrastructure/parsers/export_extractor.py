from pathlib import Path

from tree_sitter import Node, Tree

from codebase_assistant.domain.value_objects.export_reference import ExportReference


class ExportExtractor:
    def extract(self, tree: Tree, file_path: Path) -> list[ExportReference]:
        exports: list[ExportReference] = []

        for node in tree.root_node.named_children:
            if node.type != "export_statement":
                continue

        return exports

    def _build_export(self, node: Node, file_path: Path) -> ExportReference | None:
        pass
