import os
import sqlite3
from pathlib import Path


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_startup_creates_schema_and_seeds_home(client):
    db_path = Path(os.environ["DB_PATH"])
    assert db_path.is_file()
    assert Path(os.environ["PHOTOS_DIR"]).is_dir()

    conn = sqlite3.connect(db_path)
    try:
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        home = conn.execute("SELECT is_system FROM containers WHERE name = 'Home'").fetchone()
    finally:
        conn.close()

    assert {"dolls", "containers", "photos", "events"} <= tables
    assert home == (1,)


def test_root_reports_auth_mode(client):
    assert client.get("/").json()["auth_mode"] == "none"
