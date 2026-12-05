# Docker validation

## Re-validation on Python 3.12 — 2026-12-05 (current)

Python, the Dockerfile and the Azure environment YAML were aligned on **3.12** (previously Docker used 3.13 and Azure used 3.12). The full helper `bash scripts/validate_with_docker.sh` was run end to end on Linux with Docker Engine 29.9.3 (not WSL), through a proxy using `DOCKER_RUN_EXTRA` / `DOCKER_BUILD_EXTRA`.

| Check | Result |
|---|---|
| Python in the test container | 3.12.16 |
| Three smoke tests | PASS - 3 passed in 10.80s |
| Evaluation gate | PASS - accuracy 0.8889 against 0.85 |
| Image build, readiness, health, prediction, invalid input (422), UID 10001, container removal | PASS |
| Helper script run unmodified behind a TLS-intercepting proxy | FAILED (pip `CERTIFICATE_VERIFY_FAILED`); the proxy/CA options now exist to handle this |
| Local OTLP trace receipt | PASS in the in-process pytest only; not checked from the running container |
| `scripts/docker_smoke.py` (the `make docker-smoke` path) | NOT RUN: it needs scikit-learn on the host Python |
| Azure ML, ACR, AKS, Azure Monitor, vulnerability scanning | NOT RUN |

Logs: [preparation](docs/evidence-2026-12-05-preparation.log), [Docker smoke](docs/evidence-2026-12-05-smoke.log). Timing differs from the 2026-11-28 run because the machines differ.

## Original validation — 2026-11-28 on Python 3.13 (historical)

Validation date: November 28, 2026 (America/Phoenix). Original RC3 source files and historical evidence are preserved unchanged. This report supersedes their Docker-blocked status; it does not change their historical contents.

| Check | Result | Evidence |
|---|---|---|
| Docker client/server access in Ubuntu WSL 2 | PASS | docs/student-docker-smoke.log |
| Three smoke tests in Python 3.13.18 container | PASS — 3 passed in 29.94s | docs/student-docker-preparation.log |
| Fresh approved model generation | PASS — accuracy 0.8889 against 0.85 | docs/student-docker-preparation.log |
| Original Dockerfile build | PASS | docs/student-docker-smoke.log |
| Live readiness and health | PASS — HTTP 200 | docs/student-docker-smoke.log |
| Prediction | PASS — class 0 for sample Iris input | docs/student-docker-smoke.log |
| Invalid input rejection | PASS — HTTP 422 | docs/student-docker-smoke.log |
| Container user | PASS — UID 10001 | docs/student-docker-smoke.log |
| Test container removal | PASS | docs/student-docker-smoke.log |
| Image dependency compatibility | PASS — pip check | docs/student-docker-environment.log |
| Cloud deployment and telemetry integration | PENDING | Not attempted |

## Execution method

Ubuntu provides Python 3.12.3. To avoid changing system Python, a temporary python:3.13-slim container installed requirements-dev.txt, ran pytest, and executed scripts/prepare_model.py. Then scripts/validate_prepared_docker.py used Ubuntu Python's standard library to build the original Dockerfile and exercise the actual container over a random loopback-only port. This is equivalent coverage of the original Docker smoke HTTP checks, plus UID verification, but the original scripts/docker_smoke.py was not executed directly.

An initial preparation attempt failed because the container mounted the parent workspace rather than the scaffold. No tests ran in that attempt. Retrying with an explicit scaffold mount succeeded. The published preparation log records that successful retry.

Docker Engine: 29.9.3; Docker Desktop: 4.100.1. Base image resolved to:

`python:3.13-slim@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7`

Built local image: `iris-inference:rc3-student-validation`

Image ID returned by Docker inspect:

`sha256:e9a1e99e97f8db0077838fae47d60ab35ffc4f02bd5e322a5cb0dc755a21ac4c`

The image remains locally for inspection; the test container and temporary preparation container were removed. The ZIP contains source, guides and logs, not a Docker image or generated model. Reproduction regenerates the approved model.

## Reproduce in Ubuntu WSL

From the extracted scaffold root, run `bash scripts/validate_with_docker.sh`. This helper combines the commands used above and writes fresh logs under student-results; its syntax was checked with bash -n. The helper itself was not rerun as a combined end-to-end invocation. It needs working Docker integration and network access. No Python 3.13 installation in Ubuntu is required. Read STUDENT_GUIDE.md for alternatives and cleanup.

## Remaining limits

Azure ML, ACR, AKS, Azure Monitor and GitHub-hosted execution remain PENDING. No cloud resources were created. Vulnerability scanning, upstream dependency verification, full privacy review and Python 3.12 cloud compatibility remain pending. Direct requirements are pinned, but transitive dependencies and base image tags can change; the environment log records this run rather than providing a complete lock file. Successful smoke tests are not production certification.
