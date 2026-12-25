#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
mkdir -p verification results figures
Rscript analysis/check.R
python analysis/audit.py
python analysis/bounds.py
python analysis/scenarios.py > verification/scenarios.txt
python analysis/countermodels.py > verification/countermodels.txt
python analysis/draw.py
