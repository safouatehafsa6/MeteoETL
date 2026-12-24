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


def test_station_daily_rejects_invalid_limit():
    assert client.get("/stations/Agadir/daily?limit=-1").status_code == 422
    assert client.get("/stations/Agadir/daily?limit=0").status_code == 422
    assert client.get("/stations/Agadir/daily?limit=1000").status_code == 422


def test_station_daily_unknown_station_returns_404(monkeypatch):
    import api.main as main

    class FakeConn:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def execute(self, *args, **kwargs):
            return []

    class FakeEngine:
        def connect(self):
            return FakeConn()

    monkeypatch.setattr(main, "db", lambda: FakeEngine())
    assert client.get("/stations/Inconnue/daily").status_code == 404


def test_station_daily_returns_503_without_database(monkeypatch):
    import api.main as main

    def boom():
        raise RuntimeError("no db")

    monkeypatch.setattr(main, "db", boom)
    assert client.get("/stations/Agadir/daily").status_code == 503
