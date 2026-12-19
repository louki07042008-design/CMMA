import pytest

from backend.app import config
from backend.app.database import db
from backend.app.services import document_service


@pytest.fixture
def isolated_database(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATABASE_PATH", tmp_path / "recallx-test.sqlite3")
    monkeypatch.setattr(document_service, "UPLOAD_DIRECTORY", tmp_path / "uploads")
    db.initialize_database()
    db.seed_sample_data()
    return tmp_path
