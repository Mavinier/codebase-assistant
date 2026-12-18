import os
from urllib import parse

import pytest


@pytest.fixture(scope="session", autouse=True)
def validate_test_database_url() -> None:
    db_url = os.environ.get("TEST_DATABASE_URL")
    if not db_url:
        pytest.exit("db_url is not defined", returncode=1)

    db_url_parsed = parse.urlparse(db_url)

    if db_url_parsed.hostname not in {"localhost", "127.0.0.1", "::1"}:
        pytest.exit("hostname not defined", returncode=1)

    if db_url_parsed.port != 15432:
        pytest.exit("port must be 15432", returncode=1)

    if not db_url_parsed.scheme.startswith("postgresql"):
        pytest.exit(
            "a valid postgresql must start with the postgresql protocol", returncode=1
        )

    db_name = db_url_parsed.path.lstrip("/")

    if db_name != "codebase_assistant_test":
        pytest.exit("database must be codebase_assistant_test", returncode=1)
