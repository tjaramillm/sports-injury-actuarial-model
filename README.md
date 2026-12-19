# sports-injury-actuarial-model

Modelo actuarial de riesgo de lesión en fichajes de fútbol (Proyecto 1 de la transición Seguros → Sports Analytics).

**Plan:** supervivencia (`lifelines`) para duración/recurrencia + probabilidad de lesión a 30 días (`xgboost`) + índice financiero (costo esperado de baja vs. valor de mercado/salario).

## Estructura

```
src/
  download_statsbomb_minutes.py        # minutos por partido (StatsBomb Open Data)
  download_transfermarkt_datasets.py   # players, appearances (minutos), valuations (dcaribou)
  download_fbref_minutes.py            # minutos por temporada (FBref via soccerdata)
  scrape_tm_injuries.py                # lesiones por jugador (Transfermarkt)
data/raw/        # no se versiona
data/processed/  # no se versiona
```

## Arranque

```bash
bash setup.sh              # venv + dependencias + git init
bash setup.sh --github     # además crea el repo en GitHub (requiere `gh auth login`)
source .venv/bin/activate          # Linux/macOS
# .venv\Scripts\Activate.ps1         # Windows PowerShell
# source .venv/Scripts/activate     # Windows Git Bash

python src/download_statsbomb_minutes.py
python src/download_transfermarkt_datasets.py
python src/scrape_tm_injuries.py --competition GB1 --limit 30
python src/download_fbref_minutes.py
```

> En Windows, `setup.sh` llama a `python3`; si no existe, crea el entorno con `python -m venv .venv`
> e instala con `.venv\Scripts\python -m pip install -r requirements.txt`.

Los cuatro scripts fueron probados el 2026-12-19 (Windows 11, Python 3.11).

## Fuentes y limitaciones

| Dato | Fuente | Nota |
|---|---|---|
| Minutos por partido | Transfermarkt datasets (`appearances`), StatsBomb | Base de la exposición |
| Lesiones | Transfermarkt `/verletzungen/` | Sin API; scraping con pausas, uso personal |
| xG avanzado | StatsBomb Open Data, Understat | FBref retiró sus stats avanzadas en ene-2026 |
| Valor de mercado | Transfermarkt datasets (`player_valuations`) | Para el índice financiero |

## Roadmap inmediato
- [ ] Unir minutos + lesiones en una tabla jugador-día (exposición acumulada 7/28 días)
- [ ] Kaplan-Meier y Cox por posición/edad
- [ ] Baseline XGBoost a 30 días con validación temporal
