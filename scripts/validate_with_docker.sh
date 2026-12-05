#!/usr/bin/env bash
# Validate the pipeline end to end with Docker (Linux, macOS, or Windows via WSL 2).
# Requires: Bash, Python 3 (stdlib only, for orchestration) and a running Docker engine.
#
# Behind a corporate proxy / custom CA? Pass extra docker arguments, e.g.
#   DOCKER_RUN_EXTRA="--network host -e HTTPS_PROXY -e PIP_CERT=/ca.crt -v /path/ca.crt:/ca.crt:ro" \
#   DOCKER_BUILD_EXTRA="--network host --build-arg HTTPS_PROXY -f Dockerfile.proxy" \
#   bash scripts/validate_with_docker.sh
set -euo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$ROOT"
PY_IMAGE=${PY_IMAGE:-python:3.12-slim}   # keep in sync with Dockerfile and environments/*.yml

docker info >/dev/null 2>&1 || { echo "ERROR: Docker engine not reachable. Start Docker and retry." >&2; exit 2; }
mkdir -p student-results
# shellcheck disable=SC2086  # DOCKER_RUN_EXTRA is intentionally word-split
docker run --rm --mount "type=bind,source=$ROOT,target=/work" -w /work \
  -e HOST_UID="$(id -u)" -e HOST_GID="$(id -g)" ${DOCKER_RUN_EXTRA:-} \
  "$PY_IMAGE" bash -lc \
  'python --version && pip install --no-cache-dir -r requirements-dev.txt \
   && python -m pytest -q -s -p no:cacheprovider tests && python scripts/prepare_model.py; rc=$?; \
   chown -R "$HOST_UID:$HOST_GID" /work/approved_model /work/student-results 2>/dev/null; exit $rc' \
  2>&1 | tee student-results/docker-preparation.log
python3 scripts/validate_prepared_docker.py 2>&1 | tee student-results/docker-smoke.log
