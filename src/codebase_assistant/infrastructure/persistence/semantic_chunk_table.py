from sqlalchemy import Column, Integer, MetaData, String, Table, Text

semantic_chunks_metadata = MetaData()

semantic_chunks = Table(
    "semantic_chunks",
    semantic_chunks_metadata,
    Column("chunk_id", String(64), primary_key=True),
    Column("repository_id", Text, nullable=False),
    Column("content", Text, nullable=False),
    Column("commit_sha", String(64), nullable=False),
    Column("file_path", Text, nullable=False),
    Column("start_line", Integer, nullable=False),
    Column("end_line", Integer, nullable=False),
    Column("start_column", Integer, nullable=False),
    Column("end_column", Integer, nullable=False),
    Column("symbol_id", String(64), nullable=True),
)
