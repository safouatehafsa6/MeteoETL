import sys
import types

# Si src/db.py n'est pas encore dans develop, on fournit un faux module
try:
    import src.db  # noqa: F401
except ImportError:
    fake = types.ModuleType("src.db")
    fake.get_engine = lambda: None
    sys.modules["src.db"] = fake

from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_version(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "9.9.9")
    r = client.get("/version")
    assert r.status_code == 200
    assert r.json()["version"] == "9.9.9"
    assert "pod" in r.json()


def test_ready_returns_503_without_database(monkeypatch):
    import api.main as main

    def boom():
        raise RuntimeError("no db")

    monkeypatch.setattr(main, "db", boom)
    assert client.get("/ready").status_code == 503


def test_stations_returns_503_without_database(monkeypatch):
    import api.main as main

    def boom():
        raise RuntimeError("no db")

    monkeypatch.setattr(main, "db", boom)
    assert client.get("/stations").status_code == 503
