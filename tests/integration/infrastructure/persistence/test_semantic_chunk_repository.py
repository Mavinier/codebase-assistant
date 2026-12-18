import os

import pytest
from sqlalchemy import create_engine, insert, inspect, select

from codebase_assistant.infrastructure.persistence.semantic_chunk_table import (
    semantic_chunks,
)

CHUNK_ID = "5e4a2dc58565a1dbad94500fd1e141d70365f9fa39944dd7adabdd69071db80b"


def test_semantic_chunks_schema() -> None:
    db_url = os.environ.get("TEST_DATABASE_URL")
    if not db_url:
        pytest.fail("TEST_DATABASE_URL is not defined")
    engine = create_engine(db_url)

    try:
        with engine.connect() as connection:
            transaction = connection.begin()
            try:
                inspector = inspect(connection)
                assert inspector.has_table("semantic_chunks")
                columns = inspector.get_columns("semantic_chunks")
                columns_by_name = {column["name"]: column for column in columns}

                assert set(columns_by_name) == {
                    "chunk_id",
                    "repository_id",
                    "content",
                    "commit_sha",
                    "file_path",
                    "start_line",
                    "end_line",
                    "start_column",
                    "end_column",
                    "symbol_id",
                }

                nullable_columns = {
                    name
                    for name, column in columns_by_name.items()
                    if column["nullable"]
                }
                assert nullable_columns == {"symbol_id"}

                pk = inspector.get_pk_constraint("semantic_chunks")
                assert pk["constrained_columns"] == ["chunk_id"]

                payload = {
                    "chunk_id": CHUNK_ID,
                    "repository_id": "repository-id-test",
                    "content": "class Car {}",
                    "commit_sha": "329e26523b82cd105cec2c0163d4905ea880b464",
                    "file_path": "src/domain/car.ts",
                    "start_line": 0,
                    "end_line": 0,
                    "start_column": 0,
                    "end_column": 0,
                    "symbol_id": None,
                }
                ins = insert(semantic_chunks).values(**payload)
                connection.execute(ins)

                sel = select(semantic_chunks).where(
                    semantic_chunks.c.chunk_id == CHUNK_ID
                )
                result = connection.execute(sel).mappings().one()
                assert dict(result) == payload
            finally:
                transaction.rollback()
    finally:
        engine.dispose()


def test_save_many() -> None:
