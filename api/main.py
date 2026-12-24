import os
import socket

from fastapi import FastAPI, HTTPException, Query
from sqlalchemy import text

from src.db import get_engine

app = FastAPI(title="MeteoETL API")

_engine = None


def db():
    """Crée la connexion à la demande (l'API démarre même sans base)."""
    global _engine
    if _engine is None:
        _engine = get_engine()
    return _engine


@app.get("/health")
def health():
    # liveness : le processus répond
    return {"status": "ok"}


@app.get("/ready")
def ready():
    # readiness : la base répond
    try:
        with db().connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"db": "ok"}
    except Exception:
        raise HTTPException(status_code=503, detail="database unavailable")


@app.get("/version")
def version():
    return {"version": os.getenv("APP_VERSION", "dev"), "pod": socket.gethostname()}


@app.get("/stations/{station_id}/daily")
def station_daily(station_id: str, limit: int = Query(30, ge=1, le=366)):
    query = text(
        "SELECT * FROM meteo_daily WHERE station = :s "
        "ORDER BY date DESC LIMIT :n"
    )
    try:
        with db().connect() as conn:
            rows = conn.execute(query, {"s": station_id, "n": limit})
            result = [dict(r._mapping) for r in rows]
    except Exception:
        raise HTTPException(status_code=503, detail="database unavailable")
    if not result:
        raise HTTPException(status_code=404, detail="station not found")
    return result

@app.get("/stations")
def stations():
    try:
        with db().connect() as conn:
            rows = conn.execute(
                text("SELECT DISTINCT station FROM meteo_daily ORDER BY station")
            )
            return [r[0] for r in rows]
    except Exception:
        raise HTTPException(status_code=503, detail="database unavailable")
