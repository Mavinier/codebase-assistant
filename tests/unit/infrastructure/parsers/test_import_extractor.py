from pathlib import Path

import pytest

from codebase_assistant.domain.value_objects.import_reference import ImportReference
from codebase_assistant.domain.value_objects.source_format import SourceFormat
from codebase_assistant.domain.value_objects.symbol_location import SymbolLocation
from codebase_assistant.infrastructure.parsers.import_extractor import ImportExtractor
from codebase_assistant.infrastructure.parsers.javascript_parser import JavaScriptParser
from codebase_assistant.infrastructure.parsers.typescript_parser import TypeScriptParser


@pytest.fixture
def parser() -> TypeScriptParser:
    return TypeScriptParser()


@pytest.fixture
def js_parser() -> JavaScriptParser:
    return JavaScriptParser()


def test_extracts_named_static_import(parser: TypeScriptParser) -> None:
    tree = parser.parse(b"""import { PI, add } from "./mathUtils";""", SourceFormat.TS)

    import_extractor = ImportExtractor()
    imports = import_extractor.extract(tree, Path("src/utils/calculator.ts"))

    assert not tree.root_node.has_error
    assert len(imports) == 1
    assert imports[0].file_path == Path("src/utils/calculator.ts")
    assert imports[0].module_specifier == "./mathUtils"
    assert imports[0].location == SymbolLocation(0, 0, 0, 38)
    assert isinstance(imports[0], ImportReference)


def test_extracts_import_without_string_fragment(parser: TypeScriptParser) -> None:
    tree = parser.parse(b"""import { PI, add } from "";""", SourceFormat.TS)

    import_extractor = ImportExtractor()
    imports = import_extractor.extract(tree, Path("src/utils/calculator.ts"))

    assert not tree.root_node.has_error
    assert len(imports) == 0


def test_extracts_multiple_imports(parser: TypeScriptParser) -> None:
    tree = parser.parse(
        b"""
        import { PI, add } from "./mathUtils";
        import { useEffect } from "react";
        """,
        SourceFormat.TS,
    )

    import_extractor = ImportExtractor()
    imports = import_extractor.extract(tree, Path("src/utils/calculator.ts"))

    assert not tree.root_node.has_error
    assert len(imports) == 2
    assert imports[0].module_specifier == "./mathUtils"
    assert imports[0].location == SymbolLocation(1, 1, 8, 46)
    assert isinstance(imports[0], ImportReference)

    assert imports[1].module_specifier == "react"
    assert imports[1].location == SymbolLocation(2, 2, 8, 42)
    assert isinstance(imports[1], ImportReference)


def test_import_extractor_without_imports(parser: TypeScriptParser) -> None:
    tree = parser.parse(b"const age: number = 1;", SourceFormat.TS)

    import_extractor = ImportExtractor()
    imports = import_extractor.extract(tree, Path("src/utils/calculator.ts"))

    assert not tree.root_node.has_error
    assert len(imports) == 0


@pytest.mark.parametrize(
    ("source_code", "module_specifier", "localization"),
    [
        (b"""import React from "react";""", "react", SymbolLocation(0, 0, 0, 26)),
        (
            b"""import * as utils from "./utils";""",
            "./utils",
            SymbolLocation(0, 0, 0, 33),
        ),
        (b"""import "./setup";""", "./setup", SymbolLocation(0, 0, 0, 17)),
        (
            b"""import type { User } from "./types";""",
            "./types",
            SymbolLocation(0, 0, 0, 36),
        ),
    ],
)
def test_import_extractor_with_static_imports(
    parser: TypeScriptParser,
    source_code: bytes,
    module_specifier: str,
    localization: SymbolLocation,
) -> None:
    tree = parser.parse(source_code, SourceFormat.TS)

    import_extractor = ImportExtractor()
    imports = import_extractor.extract(tree, Path("src/utils/calculator.ts"))

    assert not tree.root_node.has_error
    assert len(imports) == 1
    assert imports[0].module_specifier == module_specifier
    assert imports[0].location == localization


@pytest.mark.parametrize(
    ("source_code", "module_specifier", "localization", "file_path", "source_format"),
    [
        (
            b"""import { add } from "./math";""",
            "./math",
            SymbolLocation(0, 0, 0, 29),
            Path("example.ts"),
            SourceFormat.TS,
        ),
        (
            b"""import { Button } from "./Button";""",
            "./Button",
            SymbolLocation(0, 0, 0, 34),
            Path("Example.tsx"),
            SourceFormat.TSX,
        ),
    ],
)
def test_import_extractor_with_typescript_extension(
    parser: TypeScriptParser,
    source_code: bytes,
    module_specifier: str,
    localization: SymbolLocation,
    file_path: Path,
    source_format: SourceFormat,
) -> None:
    tree = parser.parse(source_code, source_format)

    import_extractor = ImportExtractor()
    imports = import_extractor.extract(tree, file_path)

    assert not tree.root_node.has_error
    assert len(imports) == 1
    assert imports[0].module_specifier == module_specifier
    assert imports[0].location == localization


@pytest.mark.parametrize(
    ("source_code", "module_specifier", "localization", "file_path", "source_format"),
    [
        (
            b"""import { readFile } from "node:fs/promises";""",
            "node:fs/promises",
            SymbolLocation(0, 0, 0, 44),
            Path("example.js"),
            SourceFormat.JS,
        ),
        (
            b"""import React from "react";""",
            "react",
            SymbolLocation(0, 0, 0, 26),
            Path("Example.jsx"),
            SourceFormat.JSX,
        ),
    ],
)
def test_import_extractor_with_javascript_extension(
    js_parser: JavaScriptParser,
    source_code: bytes,
    module_specifier: str,
    localization: SymbolLocation,
    file_path: Path,
    source_format: SourceFormat,
) -> None:
    tree = js_parser.parse(source_code, source_format)

    import_extractor = ImportExtractor()
    imports = import_extractor.extract(tree, file_path)

    assert not tree.root_node.has_error
    assert len(imports) == 1
    assert imports[0].module_specifier == module_specifier
    assert imports[0].location == localization


@pytest.mark.parametrize(
    ("source_code", "file_path"),
    [
        (
            b"""import("module");""",
            Path("example.js"),
        ),
        (b"""require("module");""", Path("example.js")),
    ],
)
def test_ignores_dynamic_import_and_require_calls(
    parser: TypeScriptParser,
    source_code: bytes,
    file_path: Path,
) -> None:
    tree = parser.parse(source_code, SourceFormat.TS)

    import_extractor = ImportExtractor()
    imports = import_extractor.extract(tree, file_path)

    assert not tree.root_node.has_error
    assert len(imports) == 0
