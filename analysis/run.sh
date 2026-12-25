#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
mkdir -p verification results figures
py="${AUDIT_PYTHON:-python}"
Rscript analysis/check.R
Rscript analysis/extend.R
"$py" -B analysis/audit.py
"$py" -B analysis/bounds.py
"$py" -B analysis/scenarios.py > verification/scenarios.txt
"$py" -B analysis/countermodels.py > verification/countermodels.txt
"$py" -B analysis/compact.py
"$py" -B analysis/contrasts.py
"$py" -B analysis/friedman.py
"$py" -B analysis/rankcheck.py
"$py" -B analysis/rankmoments.py > verification/rankmoments.txt
"$py" -B analysis/rankmeans.py
"$py" -B analysis/ocular.py > verification/ocular.txt
"$py" -B analysis/draw.py
