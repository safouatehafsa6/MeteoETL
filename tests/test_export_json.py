import json
from pathlib import Path

import pandas as pd
import pytest
from src.export_json import export_summary_json

SAMPLE = Path(__file__).resolve().parents[1] / "data" / "sample" / "meteo_sample.csv"


def make_df():
    return pd.DataFrame({
        "date": ["2026-01-01 06:00", "2026-01-02 06:00", "2026-01-01 06:00"],
        "station": ["Agadir", "Agadir", "Casablanca"],
        "temperature": [10.0, 20.0, 5.0],
        "humidity": [50.0, 60.0, 70.0],
        "pressure": [1010.0, 1012.0, 1008.0],
        "wind_speed": [5.0, 15.0, 8.0],
    })


def test_stats_par_station(tmp_path):
    out = tmp_path / "summary.json"
    export_summary_json(make_df(), out)
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["Agadir"] == {
        "temperature_mean": 15.0,
        "temperature_min": 10.0,
        "temperature_max": 20.0,
        "count": 2,
    }
    assert data["Casablanca"]["count"] == 1


def test_valeurs_manquantes(tmp_path):
    df = make_df()
    df.loc[1, "temperature"] = None
    data = export_summary_json(df, tmp_path / "s.json")
    assert data["Agadir"]["temperature_mean"] == 10.0
    assert data["Agadir"]["count"] == 2


def test_dataframe_vide(tmp_path):
    out = tmp_path / "vide.json"
    export_summary_json(make_df().iloc[0:0], out)
    assert json.loads(out.read_text(encoding="utf-8")) == {}


def test_colonne_manquante(tmp_path):
    with pytest.raises(ValueError):
        export_summary_json(pd.DataFrame({"station": ["A"]}), tmp_path / "x.json")


def test_sur_echantillon(tmp_path):
    df = pd.read_csv(SAMPLE)
    data = export_summary_json(df, tmp_path / "sample.json")
    assert "Agadir" in data
    assert sum(v["count"] for v in data.values()) == len(df)


def test_retour_correspond_fichier_json(tmp_path):
    out = tmp_path / "summary_check.json"
    returned = export_summary_json(make_df(), out)
    with out.open("r", encoding="utf-8") as f:
        assert returned == json.load(f)
