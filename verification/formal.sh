#!/usr/bin/env bash
set -euo pipefail
cd formal
lake build
lake env lean Check.lean
