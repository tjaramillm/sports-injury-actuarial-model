"""Minutos por jugador-temporada desde FBref via soccerdata.

Uso:
    python src/download_fbref_minutes.py --leagues ENG-Premier League --seasons 2023 2024

Importante: en enero 2026 FBref retiro sus estadisticas avanzadas (xG, etc.) por la
salida del proveedor Opta. Las estadisticas basicas (minutos, partidos) siguen
publicadas, que es lo que necesitamos para la exposicion. Para xG/xT/VAEP usa
StatsBomb Open Data o Understat (soccerdata.Understat).
FBref limita requests: soccerdata cachea en ~/soccerdata; la primera corrida es lenta.
"""
import argparse
import sys
from pathlib import Path

import soccerdata as sd

sys.stdout.reconfigure(encoding="utf-8")  # nombres con tildes en consola Windows
OUT = Path("data/raw")


def main(leagues, seasons):
    OUT.mkdir(parents=True, exist_ok=True)
    fb = sd.FBref(leagues=leagues, seasons=seasons)
    df = fb.read_player_season_stats(stat_type="standard")
    df.columns = ["_".join([str(c) for c in col if c]) if isinstance(col, tuple) else col for col in df.columns]
    df = df.reset_index()
    path = OUT / "fbref_player_season_standard.csv"
    df.to_csv(path, index=False)
    print(df.shape, "->", path)
    print([c for c in df.columns if "Min" in c or "MP" in c or "Starts" in c])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--leagues", nargs="+", default=["ENG-Premier League"])
    ap.add_argument("--seasons", nargs="+", default=["2023", "2024"])
    a = ap.parse_args()
    main(a.leagues, a.seasons)
