from pathlib import Path

import pytest

from codebase_assistant.domain.value_objects.export_reference import ExportReference
from codebase_assistant.domain.value_objects.source_format import SourceFormat
from codebase_assistant.domain.value_objects.symbol_location import SymbolLocation
from codebase_assistant.infrastructure.parsers.export_extractor import ExportExtractor
from codebase_assistant.infrastructure.parsers.javascript_parser import JavaScriptParser
from codebase_assistant.infrastructure.parsers.typescript_parser import TypeScriptParser


@pytest.fixture
def parser() -> TypeScriptParser:
    return TypeScriptParser()


@pytest.fixture
def js_parser() -> JavaScriptParser:
    return JavaScriptParser()


def test_extracts_named_export_with_alias(parser: TypeScriptParser) -> None:
    tree = parser.parse(b"""export { internalName as publicName };""", SourceFormat.TSX)

    export_extractor = ExportExtractor()
    exports = export_extractor.extract(tree, Path("src/utils/test.tsx"))

    assert not tree.root_node.has_error
    assert len(exports) == 1
    assert isinstance(exports[0], ExportReference)
    assert exports[0].local_name == "internalName"
    assert exports[0].exported_name == "publicName"
    assert exports[0].location == SymbolLocation(0, 0, 9, 35)


def test_extracts_named_export_without_alias(parser: TypeScriptParser) -> None:
    tree = parser.parse(b"""export { internalName };""", SourceFormat.TSX)

    export_extractor = ExportExtractor()
    exports = export_extractor.extract(tree, Path("src/utils/test.tsx"))

    assert not tree.root_node.has_error
    assert isinstance(exports[0], ExportReference)
    assert len(exports) == 1
    assert exports[0].local_name == "internalName"
    assert exports[0].exported_name == "internalName"
    assert exports[0].location == SymbolLocation(0, 0, 9, 21)


def test_extracts_named_export_with_various_specifiers(
    parser: TypeScriptParser,
) -> None:
    tree = parser.parse(b"""export { first, second as renamed };""", SourceFormat.TSX)

    export_extractor = ExportExtractor()
    exports = export_extractor.extract(tree, Path("src/utils/test.tsx"))

    assert not tree.root_node.has_error
    assert len(exports) == 2
    assert isinstance(exports[0], ExportReference)
    assert exports[0].local_name == "first"
    assert exports[0].exported_name == "first"
    assert exports[0].location == SymbolLocation(0, 0, 9, 14)

    assert exports[1].local_name == "second"
    assert exports[1].exported_name == "renamed"
    assert exports[1].location == SymbolLocation(0, 0, 16, 33)


def test_extracts_named_export_without_exports(parser: TypeScriptParser) -> None:
    tree = parser.parse(b"""const value = 1;""", SourceFormat.TSX)

    export_extractor = ExportExtractor()
    exports = export_extractor.extract(tree, Path("src/utils/test.tsx"))

    assert not tree.root_node.has_error
    assert len(exports) == 0


@pytest.mark.parametrize(
    "source_code",
    [
        b"""export default value;""",
        b"""export * from "./module";""",
        b"""export { value } from "./module";""",
        b"""export const count = 1;""",
        b"""export type { Value };""",
        b"""export { value as default };""",
        b"""export { type Value };""",
        b"""export { value, type Value };""",
    ],
)
def test_extracts_unsupportted_exports(
    parser: TypeScriptParser, source_code: bytes
) -> None:
    tree = parser.parse(source_code, SourceFormat.TS)
    export_extractor = ExportExtractor()
    exports = export_extractor.extract(tree, Path("src/utils/calculator.ts"))

    assert not tree.root_node.has_error
    assert len(exports) == 0


@pytest.mark.parametrize(
    ("source_code", "file_path", "source_format"),
    [
        (b"""export { value as publicValue };""", Path("example.ts"), SourceFormat.TS),
        (
            b"""export { value as publicValue };""",
            Path("example.tsx"),
            SourceFormat.TSX,
        ),
    ],
)
def test_export_extractor_with_typescript_extension(
    parser: TypeScriptParser,
    source_code: bytes,
    file_path: Path,
    source_format: SourceFormat,
) -> None:
    tree = parser.parse(source_code, source_format)

    export_extractor = ExportExtractor()
    exports = export_extractor.extract(tree, file_path)

    assert not tree.root_node.has_error
    assert len(exports) == 1


@pytest.mark.parametrize(
    ("source_code", "file_path", "source_format"),
    [
        (b"""export { value as publicValue };""", Path("example.js"), SourceFormat.JS),
        (
            b"""export { value as publicValue };""",
            Path("example.jsx"),
            SourceFormat.JSX,
        ),
    ],
)
def test_export_extractor_with_javascript_extension(
    js_parser: JavaScriptParser,
    source_code: bytes,
    file_path: Path,
    source_format: SourceFormat,
) -> None:
    tree = js_parser.parse(source_code, source_format)

    export_extractor = ExportExtractor()
    exports = export_extractor.extract(tree, file_path)

    assert not tree.root_node.has_error
    assert len(exports) == 1
