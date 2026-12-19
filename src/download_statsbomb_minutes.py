"""Minutos jugados por jugador y partido desde StatsBomb Open Data.

Uso:
    python src/download_statsbomb_minutes.py                 # Mundial 2022 (43/106)
    python src/download_statsbomb_minutes.py --competition 11 --season 90   # La Liga 2020/21

Nota: StatsBomb Open Data NO trae lesiones; sirve para practicar la parte de
exposición (minutos) y features de carga. Si el jugador sigue en cancha al final
(to=None) se usa el último reloj registrado en el partido (incluye prórroga; mínimo 90).
StatsBomb a veces registra posiciones solapadas (p. ej. un 'Tactical Shift' abierto),
por eso se toma la unión de intervalos en lugar de sumarlos.
"""
import argparse
import sys
import warnings
from pathlib import Path

import pandas as pd
from statsbombpy import sb

warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")  # nombres con tildes en consola Windows
OUT = Path("data/raw")


def clock_to_min(s):
    if s is None or (isinstance(s, float) and pd.isna(s)):
        return None
    m, sec = str(s).split(":")[:2]
    return int(m) + int(sec) / 60


def match_end_from_lineups(lineups, default=90.0):
    """Último reloj 'to' registrado en el partido (captura la prórroga)."""
    ends = [clock_to_min(p.get("to")) for df in lineups.values()
            for pos in df["positions"] for p in (pos or [])]
    return max([e for e in ends if e is not None] + [default])


def minutes_from_positions(positions, match_end=90.0):
    """Minutos en cancha = longitud de la unión de intervalos [from, to]."""
    intervals = sorted(
        (clock_to_min(p.get("from")) or 0.0,
         match_end if clock_to_min(p.get("to")) is None else clock_to_min(p.get("to")))
        for p in positions or []
    )
    total, cur_start, cur_end = 0.0, None, None
    for start, end in intervals:
        if cur_end is None or start > cur_end:
            if cur_end is not None:
                total += cur_end - cur_start
            cur_start, cur_end = start, end
        else:
            cur_end = max(cur_end, end)
    if cur_end is not None:
        total += cur_end - cur_start
    return round(total, 1)


def main(competition_id, season_id):
    OUT.mkdir(parents=True, exist_ok=True)
    matches = sb.matches(competition_id=competition_id, season_id=season_id)
    rows = []
    for _, m in matches.iterrows():
        lineups = sb.lineups(match_id=m["match_id"])
        match_end = match_end_from_lineups(lineups)
        for team, df in lineups.items():
            for _, p in df.iterrows():
                rows.append(
                    {
                        "match_id": m["match_id"],
                        "match_date": m["match_date"],
                        "team": team,
                        "player_id": p["player_id"],
                        "player_name": p["player_name"],
                        "minutes": minutes_from_positions(p["positions"], match_end),
                    }
                )
    df = pd.DataFrame(rows)
    df = df[df["minutes"] > 0]
    path = OUT / f"statsbomb_minutes_{competition_id}_{season_id}.csv"
    df.to_csv(path, index=False)
    print(f"{len(matches)} partidos | {df['player_id'].nunique()} jugadores | {len(df)} filas -> {path}")
    print(df.groupby("player_name")["minutes"].sum().sort_values(ascending=False).head(5))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--competition", type=int, default=43)
    ap.add_argument("--season", type=int, default=106)
    a = ap.parse_args()
    main(a.competition, a.season)
