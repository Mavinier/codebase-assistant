from pathlib import Path

from tree_sitter import Node, Tree

from codebase_assistant.domain.value_objects.export_reference import ExportReference
from codebase_assistant.domain.value_objects.symbol_location import SymbolLocation


class ExportExtractor:
    def extract(self, tree: Tree, file_path: Path) -> list[ExportReference]:
        exports: list[ExportReference] = []

        for node in tree.root_node.named_children:
            if node.type != "export_statement":
                continue

            extracted_export = self._build_export(node, file_path)

            if extracted_export:
                exports.extend(extracted_export)

        return exports

    def _build_export(
        self, node: Node, file_path: Path
    ) -> list[ExportReference] | None:
        exports: list[ExportReference] = []

        for child in node.children:
            if child.type == "type":
                return []

        for child in node.named_children:
            if child.type != "export_clause":
                continue

            source_node = node.child_by_field_name("source")

            if source_node is not None:
                return []

            for specifier in child.named_children:
                if specifier.type != "export_specifier":
                    continue

                for specifier_child in specifier.children:
                    if specifier_child.type == "type":
                        return []

                name_node = specifier.child_by_field_name("name")
                alias_node = specifier.child_by_field_name("alias")
                local_text_decoded = self._get_text(name_node)
                alias_text_decoded = self._get_text(alias_node)

                if alias_text_decoded == "default":
                    continue

                start_line, start_column = specifier.start_point
                end_line, end_column = specifier.end_point
                symbol_location = SymbolLocation(
                    start_line, end_line, start_column, end_column
                )

                exports.append(
                    ExportReference(
                        file_path=file_path,
                        local_name=local_text_decoded,
                        exported_name=alias_text_decoded
                        if alias_text_decoded
                        else local_text_decoded,
                        location=symbol_location,
                    )
                )

        return exports

    def _get_text(self, node: Node | None) -> str:
        if node is None or node.text is None:
            return ""
        return node.text.decode("utf-8")
