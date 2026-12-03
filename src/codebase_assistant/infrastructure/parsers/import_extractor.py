from pathlib import Path

from tree_sitter import Node, Tree

from codebase_assistant.domain.value_objects.import_reference import ImportReference
from codebase_assistant.domain.value_objects.symbol_location import SymbolLocation


class ImportExtractor:
    def extract(self, tree: Tree, file_path: Path) -> list[ImportReference]:
        imports: list[ImportReference] = []

        for node in tree.root_node.named_children:
            if node.type != "import_statement":
                continue

            extracted_import = self._build_import(node, file_path)

            if extracted_import is not None:
                imports.append(extracted_import)

        return imports

    def _build_import(self, node: Node, file_path: Path) -> ImportReference | None:
        import_node = node.child_by_field_name("source")
        if import_node is None or import_node.named_child_count == 0:
            return None

        fragment_node = import_node.named_child(0)
        if fragment_node.text is None:
            return None

        node_text_decoded = fragment_node.text.decode("utf-8")

        start_line, start_column = node.start_point
        end_line, end_column = node.end_point
        symbol_location = SymbolLocation(start_line, end_line, start_column, end_column)

        return ImportReference(
            file_path=file_path,
            module_specifier=node_text_decoded,
            location=symbol_location,
        )
