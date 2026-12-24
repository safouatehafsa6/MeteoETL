import os

from src.anomaly_detection import detect_anomalies
from src.cleaning import clean
from src.config import load_config
from src.csv_ingest import load_csv
from src.daily_aggregates import compute_daily
from src.db import get_engine
from src.missing_values import handle_missing


def run():
    config = load_config("config.yaml")
    default_csv = config["paths"]["sample_data"] + "meteo_sample.csv"
    df = load_csv(os.getenv("INPUT_CSV", default_csv))
    df = clean(df)
    df = handle_missing(df, config["strategy"]["missing_values"])
    df = detect_anomalies(df, config["thresholds"]["anomaly_zscore"], "zscore")
    daily = compute_daily(df)

    # "replace" : relancer le pipeline ne duplique pas les lignes
    with get_engine().begin() as conn:
        df.to_sql("meteo", conn, if_exists="replace", index=False)
        daily.to_sql("meteo_daily", conn, if_exists="replace", index=False)

    print(f"{len(df)} lignes et {len(daily)} agregats ecrits")


if __name__ == "__main__":
    run()
