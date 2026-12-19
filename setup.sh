#!/usr/bin/env bash
# Sesión 1 - pasos 1 y 2: entorno virtual + repo en GitHub.
# Uso: bash setup.sh            (crea venv, instala dependencias, git init)
#      bash setup.sh --github   (además crea el repo en GitHub con gh y hace push)
set -euo pipefail

python3 -m venv .venv
# Linux/macOS: .venv/bin/activate | Windows (Git Bash): .venv/Scripts/activate
if [ -f .venv/bin/activate ]; then source .venv/bin/activate; else source .venv/Scripts/activate; fi

pip install --upgrade pip
pip install -r requirements.txt

mkdir -p data/raw data/processed
touch data/raw/.gitkeep data/processed/.gitkeep

if [ ! -d .git ]; then
  git init -b main
fi
git add .
git commit -m "Esqueleto inicial: entorno, scripts de descarga y README" || true

if [ "${1:-}" = "--github" ]; then
  # Requiere: gh auth login (una sola vez)
  gh repo create sports-injury-actuarial-model --public --source=. --remote=origin --push
fi

echo "Listo. Activa el entorno con: source .venv/bin/activate"
