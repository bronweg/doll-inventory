"""
Shared test setup.

Settings and the SQLAlchemy engine are created at import time from environment
variables, so the environment must be set before `app` is imported.
"""
import os
import tempfile
from pathlib import Path

_DATA_DIR = Path(tempfile.mkdtemp(prefix="doll-inventory-tests-"))
os.environ["AUTH_MODE"] = "none"
os.environ["ALLOW_INSECURE_LOCAL"] = "true"
os.environ["DB_PATH"] = str(_DATA_DIR / "db" / "app.sqlite")
os.environ["PHOTOS_DIR"] = str(_DATA_DIR / "photos")
os.environ.pop("ROLE_GROUPS", None)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    """TestClient with the app lifespan (creates tables, seeds containers)."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def home_container_id(client):
    """ID of the seeded system container 'Home'."""
    response = client.get("/api/containers")
    assert response.status_code == 200
    home = [c for c in response.json()["items"] if c["name"] == "Home"]
    assert home, "seed container 'Home' missing"
    return home[0]["id"]
