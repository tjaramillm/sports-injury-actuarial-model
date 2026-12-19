"""Descarga las tablas del dataset abierto dcaribou/transfermarkt-datasets
(mismo que el de Kaggle 'davidcariboo/player-scores'): jugadores, apariciones
(minutos jugados por partido) y valores de mercado.

Uso:
    python src/download_transfermarkt_datasets.py

Nota: este dataset NO incluye lesiones. Para eso: src/scrape_tm_injuries.py.
El README del repo indica que las actualizaciones estan pausadas (datos hasta jul-2026).
"""
from pathlib import Path
import sys

import pandas as pd
import requests  # usa certifi: evita CERTIFICATE_VERIFY_FAILED con el almacen de Windows

BASE = "https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data"
TABLES = ["players", "appearances", "player_valuations", "games", "clubs"]
sys.stdout.reconfigure(encoding="utf-8")  # nombres con tildes en consola Windows
OUT = Path("data/raw/transfermarkt")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for t in TABLES:
        url = f"{BASE}/{t}.csv.gz"
        path = OUT / f"{t}.csv.gz"
        try:
            r = requests.get(url, timeout=300)
            r.raise_for_status()
            path.write_bytes(r.content)  # se guarda el .gz original, sin recomprimir
            df = pd.read_csv(path)
        except Exception as e:  # la URL de cada tabla sigue el patron, pero solo 'players' esta confirmada
            print(f"[WARN] {t}: {e}\n       Alternativa: descarga el zip {BASE}/transfermarkt-datasets.zip "
                  "o el dataset de Kaggle davidcariboo/player-scores")
            continue
        print(f"{t:18s} {df.shape} -> {path}")
        if t == "appearances":
            print("   columnas:", list(df.columns))


if __name__ == "__main__":
    main()
