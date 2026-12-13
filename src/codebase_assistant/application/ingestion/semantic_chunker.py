from collections.abc import Sequence
from pathlib import Path

from codebase_assistant.domain.entities.code_symbol import CodeSymbol
from codebase_assistant.domain.entities.semantic_chunk import SemanticChunk
from codebase_assistant.domain.services.chunk_id_generator import ChunkIdGenerator
from codebase_assistant.domain.value_objects.commit_sha import CommitSHA


class SemanticChunker:
    def __init__(self, chunk_id_generator: ChunkIdGenerator):
        if not isinstance(chunk_id_generator, ChunkIdGenerator):
            raise TypeError("'chunk_id_generator' must be a ChunkIdGenerator instance")
        self.chunk_id_generator = chunk_id_generator

    def construct(
        self,
        repository_id: str,
        commit_sha: CommitSHA,
        file_path: Path,
        source_code: bytes,
        symbols: Sequence[CodeSymbol],
    ) -> list[SemanticChunk]:

        self._validate_inputs(
            repository_id, commit_sha, file_path, source_code, symbols
        )

        semantic_chunks: list[SemanticChunk] = []
        line_starts = [0]
        newline_byte = b"\n"[0]

        for index, byte in enumerate(source_code):
            if byte == newline_byte:
                line_starts.append(index + 1)

        for symbol in symbols:
            if not isinstance(symbol, CodeSymbol):
                raise TypeError(f"{symbol} in symbols must be a CodeSymbol reference")

            if symbol.path != file_path:
                raise ValueError(f"{symbol.path} must be equal to {file_path}")

            if symbol.location.start_line >= len(
                line_starts
            ) or symbol.location.end_line >= len(line_starts):
                raise ValueError("symbol_location line out of bounds")

            symbol_id = symbol.id
            start_offset = (
                line_starts[symbol.location.start_line] + symbol.location.start_column
            )
            end_offset = (
                line_starts[symbol.location.end_line] + symbol.location.end_column
            )

            start_line_end = self._line_end_offset(
                symbol.location.start_line, line_starts, len(source_code)
            )
            if start_offset > start_line_end:
                raise ValueError("symbol start column out of bounds")

            end_line_end = self._line_end_offset(
                symbol.location.end_line, line_starts, len(source_code)
            )
            if end_offset > end_line_end:
                raise ValueError("symbol end column out of bounds")

            if start_offset >= end_offset:
                raise ValueError("symbol location must map to a non-empty range")

            try:
                decoded_content = source_code[start_offset:end_offset].decode("utf-8")
            except UnicodeDecodeError as error:
                raise ValueError(
                    "The symbol location is not a valid utf-8 chunk"
                ) from error

            chunk_id = self.chunk_id_generator.generate(
                repository_id=repository_id,
                commit_sha=commit_sha,
                file_path=file_path,
                location=symbol.location,
                content=decoded_content,
                symbol_id=symbol_id,
            )

            chunk = SemanticChunk(
                id=chunk_id,
                content=decoded_content,
                commit_sha=commit_sha,
                path=file_path,
                location=symbol.location,
                symbol_id=symbol_id,
            )

            semantic_chunks.append(chunk)

        return semantic_chunks

    def _validate_inputs(
        self,
        repository_id: str,
        commit_sha: CommitSHA,
        file_path: Path,
        source_code: bytes,
        symbols: Sequence[CodeSymbol],
    ) -> None:
        if not isinstance(repository_id, str):
            raise TypeError("'repository_id' must be a string instance")

        if not repository_id.strip():
            raise ValueError(
                "'repository_id' must be a non-empty and not whitespace-only string"
            )

        if not isinstance(commit_sha, CommitSHA):
            raise TypeError("'commit_sha' must be a CommitSHA instance")

        if not isinstance(file_path, Path):
            raise TypeError("'file_path' must be a Path instance")

        if file_path.is_absolute() or ".." in file_path.parts:
            raise ValueError("'file_path' must be relative and not contain '..'")

        if not isinstance(source_code, bytes):
            raise TypeError("'source_code' must be a bytes instance")

        if isinstance(symbols, (str, bytes)) or not isinstance(symbols, Sequence):
            raise TypeError("'symbols' must be a Sequence of CodeSymbol")

    def _line_end_offset(
        self, line: int, line_starts: list[int], source_length: int
    ) -> int:
        if line + 1 < len(line_starts):
            return line_starts[line + 1] - 1

        return source_length
