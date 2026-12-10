import os
import sqlite3
import subprocess
from pathlib import Path

from fastapi.testclient import TestClient

from app.db.database import get_sqlite_database_url
from app.main import app


def test_sqlite_database_path_creates_directory(monkeypatch, tmp_path):
    database_dir = tmp_path / "render-data"
    database_path = database_dir / "duolingo.db"
    monkeypatch.setenv("SQLITE_DATABASE_PATH", str(database_path))
    monkeypatch.delenv("DATABASE_URL", raising=False)

    database_url = get_sqlite_database_url()

    assert database_dir.exists()
    assert database_url == f"sqlite:///{database_path}"


def test_database_url_must_remain_sqlite(monkeypatch):
    monkeypatch.delenv("SQLITE_DATABASE_PATH", raising=False)
    monkeypatch.setenv("DATABASE_URL", "postgresql://example.invalid/db")

    try:
        get_sqlite_database_url()
    except RuntimeError as exc:
        assert "requires SQLite" in str(exc)
    else:
        raise AssertionError("Non-SQLite database URLs must be rejected")


def test_health_endpoint_checks_database():
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_fresh_database_upgrades_with_absolute_sqlite_path(tmp_path):
    database_path = tmp_path / "fresh" / "duolingo.db"
    database_path.parent.mkdir(parents=True)
    backend_dir = Path(__file__).resolve().parents[1]

    environment = os.environ.copy()
    environment["SQLITE_DATABASE_PATH"] = str(database_path)
    environment.pop("DATABASE_URL", None)

    result = subprocess.run(
        [
            str(backend_dir / "venv" / "bin" / "alembic"),
            "upgrade",
            "head",
        ],
        cwd=backend_dir,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert database_path.exists()

    connection = sqlite3.connect(database_path)
    try:
        assert connection.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }
        assert "alembic_version" in tables
        assert "user_achievements" in tables
    finally:
        connection.close()
