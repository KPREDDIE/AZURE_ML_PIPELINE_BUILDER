#!/usr/bin/env bash
# Run inside Linux/Ubuntu WSL. Requires Docker and Python 3 (stdlib only).
set -euo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$ROOT"
mkdir -p student-results
docker run --rm --mount "type=bind,source=$ROOT,target=/work" -w /work \
  python:3.13-slim bash -lc \
  'python --version && pip install --no-cache-dir -r requirements-dev.txt && python -m pytest -q -s tests && python scripts/prepare_model.py' \
  2>&1 | tee student-results/docker-preparation.log
python3 scripts/validate_prepared_docker.py 2>&1 | tee student-results/docker-smoke.log
