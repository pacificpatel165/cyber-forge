#!/usr/bin/env bash
# Week 2 — install the threat-modelling toolchain up front (pytm + its deps).
# Run once from inside level-1-foundations/week-02-threat-modelling/threat-model/
set -euo pipefail

echo "[1/4] system deps (graphviz for the DFD, Java+pandoc for seq/report)"
sudo apt update
sudo apt install -y graphviz default-jre pandoc python3-venv curl

echo "[2/4] python venv + pytm"
python3 -m venv .venv
# shellcheck disable=SC1091
. .venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt -q

echo "[3/4] plantuml.jar (only needed for --seq sequence diagrams)"
curl -L -o plantuml.jar \
  https://github.com/plantuml/plantuml/releases/latest/download/plantuml.jar || \
  echo "  (skipped — grab it later if you want sequence diagrams)"

echo "[4/4] smoke test"
python3 netmind_tm.py --list | head -3

cat <<'MSG'

Done. Each session:  . .venv/bin/activate
Generate the DFD:    python3 netmind_tm.py --dfd | dot -Tpng -o out/dfd.png
Generate a report:   python3 netmind_tm.py --report <template.md> | pandoc -f markdown -t html > out/report.html
MSG
