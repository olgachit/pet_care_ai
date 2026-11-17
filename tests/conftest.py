from pathlib import Path

import pytest

from src.database.connection import DATABASE_PATH
from src.database.schema import create_tables, migrate_conversations


@pytest.fixture
def temp_database(tmp_path, monkeypatch):
    db_path = Path(tmp_path) / "petcare-test.db"
    monkeypatch.setattr("src.database.connection.DATABASE_PATH", db_path)
    create_tables()
    migrate_conversations()
    yield db_path
