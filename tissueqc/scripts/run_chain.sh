#!/bin/zsh
set -e
cd "$(dirname "$0")"
export PYTHONPATH="$PWD/TRIDENT" PYTHONDONTWRITEBYTECODE=1
PY=../trident-plism/.venv/bin/python
$PY scripts/02_segment_tqc.py gate_otsu > logs/gate_otsu.txt 2>&1; echo "gate_otsu done"
$PY scripts/gate_check.py
for arm in tqc tqc_art icc_tqc icc_tqc_art; do $PY scripts/02_segment_tqc.py $arm > logs/$arm.txt 2>&1; echo "$arm done"; done
