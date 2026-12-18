import json
from pathlib import Path

import pandas as pd

REQUIRED_COLS = ["station", "temperature"]


def export_summary_json(df, out_path):
    """Exporte un résumé de température par station au format JSON.

    Pour chaque station, écrit la température moyenne, minimale et maximale
    ainsi que le nombre d'enregistrements. Les valeurs manquantes sont
    ignorées dans les statistiques mais comptées dans `count`. Les lignes
    sans station sont écartées. Le dossier de sortie est créé si besoin.

    Renvoie le dictionnaire écrit dans le fichier.
    """
    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing:
        raise ValueError(f"Colonnes manquantes : {missing}")

    temps = pd.to_numeric(df["temperature"], errors="coerce")
    data = pd.DataFrame({"station": df["station"], "temperature": temps})

    summary = {}
    for station, group in data.groupby("station"):
        t = group["temperature"]
        has_values = t.notna().any()
        summary[str(station)] = {
            "temperature_mean": round(float(t.mean()), 2) if has_values else None,
            "temperature_min": float(t.min()) if has_values else None,
            "temperature_max": float(t.max()) if has_values else None,
            "count": int(len(group)),
        }

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    return summary