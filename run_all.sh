#!/usr/bin/env bash
# Reproduces every table and figure from data/raw. Usage: bash run_all.sh
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONHASHSEED=0
python scripts/01_clean.py
python scripts/02_metrics.py
python scripts/03_mapping.py
python scripts/04_prisma.py
python tests/check_reference_values.py
