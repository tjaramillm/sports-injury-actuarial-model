"""Historial de lesiones por jugador desde Transfermarkt (pagina /verletzungen/).

Uso (despues de descargar players.csv.gz con download_transfermarkt_datasets.py):
    python src/scrape_tm_injuries.py --competition GB1 --min-last-season 2022 --limit 30

Salidas:
- injuries_<comp>.csv          una fila por lesion
- injuries_<comp>_players.csv  TODOS los jugadores consultados (con y sin lesiones):
                               es la poblacion expuesta, necesaria para la frecuencia.

Notas:
- Transfermarkt no ofrece API y sus terminos restringen el scraping automatizado:
  usalo solo con fines personales/educativos, con pausas largas y sin redistribuir los datos.
- Cada lesion trae: temporada, tipo, fecha inicio, fecha fin, dias de baja, partidos perdidos.
  Eso alimenta el modelo de supervivencia (duracion) y el de probabilidad a 30 dias (evento).
- Este script NO fue probado contra el sitio en vivo (estaba fuera de mi red);
  si cambia el HTML, ajusta parse_injuries().
"""
import argparse
import sys
import time
from io import StringIO
from pathlib import Path

import pandas as pd
import requests

HEADERS = {"User-Agent": "Mozilla/5.0 (research; personal project)"}
sys.stdout.reconfigure(encoding="utf-8")  # nombres con tildes en consola Windows
OUT = Path("data/raw/transfermarkt")
URL = "https://www.transfermarkt.com/-/verletzungen/spieler/{pid}"


def parse_injuries(html, pid):
    tables = pd.read_html(StringIO(html), attrs={"class": "items"})
    if not tables:
        return pd.DataFrame()
    df = tables[0].copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    df.insert(0, "player_id", pid)
    return df


def main(competition, min_last_season, limit, pause, sample, seed):
    players = pd.read_csv(OUT / "players.csv.gz")
    sel = players[
        (players["current_club_domestic_competition_id"] == competition)
        & (players["last_season"] >= min_last_season)
    ]
    # 'random' evita el sesgo de 'first': los player_id bajos son jugadores veteranos
    if sample == "random":
        sel = sel.sample(n=min(limit, len(sel)), random_state=seed)
    ids = sel["player_id"].head(limit).tolist()
    print(f"{len(sel)} jugadores candidatos; descargando {len(ids)}")

    frames, scraped = [], []
    for i, pid in enumerate(ids, 1):
        r = requests.get(URL.format(pid=pid), headers=HEADERS, timeout=30)
        if r.status_code != 200:
            print(f"[{i}/{len(ids)}] {pid}: HTTP {r.status_code}")
            if r.status_code in (403, 429):
                print("Bloqueado/limitado: para y reintenta mas tarde con pausa mayor.")
                break
            continue
        scraped.append(pid)
        try:
            frames.append(parse_injuries(r.text, pid))
        except ValueError:
            pass  # jugador sin lesiones registradas
        print(f"[{i}/{len(ids)}] {pid} ok", flush=True)
        time.sleep(pause)

    pd.DataFrame({"player_id": scraped}).to_csv(OUT / f"injuries_{competition}_players.csv", index=False)
    if frames:
        out = pd.concat(frames, ignore_index=True)
        path = OUT / f"injuries_{competition}.csv"
        out.to_csv(path, index=False)
        print(out.shape, "->", path)
        print(out.head())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--competition", default="GB1")  # GB1 = Premier League, ES1 = LaLiga, ...
    ap.add_argument("--min-last-season", type=int, default=2022)
    ap.add_argument("--limit", type=int, default=30)
    ap.add_argument("--pause", type=float, default=4.0)
    ap.add_argument("--sample", choices=["random", "first"], default="random")
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    main(a.competition, a.min_last_season, a.limit, a.pause, a.sample, a.seed)
