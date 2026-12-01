# Azure ML Pipeline Builder

A Docker-validated reference pipeline for training, evaluating and serving an Iris classification model, with optional Azure ML deployment and OpenTelemetry instrumentation.

For mid-career **MLOps, LLMOps, DevOps and platform engineers** working on artifact promotion, container delivery, workload identity and operational validation. This is a classical ML implementation: it does not include an LLM, RAG or prompt orchestration. Its delivery controls provide a foundation for those workloads.

**Start with [USAGE_GUIDE.md](USAGE_GUIDE.md).** See [STUDENT_GUIDE.md](STUDENT_GUIDE.md) for exercises and [DOCKER_VALIDATION.md](DOCKER_VALIDATION.md) for executed checks.

## Release status

| Capability | Status |
|---|---|
| Preparation, training and evaluation gate | Passed; 88.89% accuracy against an 85% threshold |
| Three smoke tests | Passed in Python 3.13.18; 29.94 seconds |
| Docker build and live inference | Passed: health, readiness, prediction, invalid-input rejection |
| Container identity | Passed: non-root UID 10001 |
| Local OTLP trace receipt | Passed; not an Azure Monitor integration test |
| Azure ML, ACR, AKS and GitHub-hosted execution | Pending |
| Production security review and vulnerability scanning | Pending |

Docker evidence was collected November 28, 2026 using Ubuntu WSL 2 and Docker Desktop. Publication is not production certification. The original failed Docker attempt remains as historical evidence.

## Architecture

```mermaid
flowchart LR
    CSV[Sample CSV] --> Prep[Prepare and split]
    Prep --> Train[Train classifier]
    Train --> Eval[Evaluate against threshold]
    Eval -->|Pass| Model[Approved model]
    Eval -->|Fail| Stop[Stop promotion]
    Model --> API[Docker inference API]
    API --> OTLP[OTLP receiver]
    Model -. Optional .-> AML[Azure ML registration]
    AML -. Optional .-> Endpoint[Managed online endpoint]
    API -. Optional .-> AKS[ACR and AKS]
```

The API exposes `/healthz`, `/readyz` and `/predict`. Only accepted artifacts reach serving. Cloud registration, private networking and backend telemetry require separate validation.

## Quick start — Linux / Ubuntu WSL 2

Requirements: Git, Bash, Python 3 for orchestration, and a working Docker Linux engine. Docker supplies Python 3.13 for tests and model preparation.

```bash
git clone https://github.com/KPREDDIE/AZURE_ML_PIPELINE_BUILDER.git
cd AZURE_ML_PIPELINE_BUILDER
docker version
bash scripts/validate_with_docker.sh
```

Expect `3 passed` and `Docker smoke PASS`; any nonzero exit means validation failed. Logs go to `student-results/`. The helper replaces the generated `approved_model/`, removes its test container and leaves the image for inspection. Windows users can enter Ubuntu with `wsl -d Ubuntu`; enable Docker Desktop integration for that distribution.

## Scaffold

```text
.
├── README.md / USAGE_GUIDE.md       # Scope and engineer operating procedures
├── STUDENT_GUIDE.md                # Guided labs and exercises
├── DOCKER_VALIDATION.md            # Executed checks and limitations
├── Dockerfile / Makefile
├── requirements-dev.txt
├── data/sample.csv
├── src/
│   ├── components/{prep,train,eval}/
│   ├── inference/                 # FastAPI, scoring and OpenTelemetry
│   └── pipeline/pipeline.yml
├── scripts/                       # Preparation and Docker validation
├── tests/test_smoke.py
├── environments/                  # Azure ML environment definitions
├── deployment/                    # Managed endpoint and AKS examples
├── observability/collector.yaml
├── .github/workflows/             # Manual Azure examples
└── docs/                          # Original and current validation evidence
```

## Deployment boundaries

Both Azure workflows are manual-only and target the `azure-lab` GitHub environment. Configure its protections, exact repository/environment-scoped OIDC trust and least-privilege Azure roles before dispatching. Naming an environment in YAML does not configure approval policies.

No credentials, generated models or container images are included. The Azure environments specify Python 3.12, which remains unvalidated by the Python 3.13 Docker results. The endpoint examples are not a complete private-network deployment: review networking before use in regulated environments. Public exposure requires approval. Cloning or pushing this repository does not provision Azure resources.

## LLMOps extension path

Replace accuracy-only evaluation with versioned task-quality, safety, latency and cost criteria. Track model, prompt and retrieval-index versions together, add redaction and access controls, and require human approval for financial actions. These are extension tasks, not implemented features.

## Evidence

- [Current Docker report](DOCKER_VALIDATION.md), [runtime inventory](docs/student-docker-environment.log), [three-test log](docs/student-docker-preparation.log) and [live Docker log](docs/student-docker-smoke.log).
- [Original RC3 validation](docs/VALIDATION.md) and [original README](docs/archive/RC3_README.md).
- [Publication provenance and changes](docs/PUBLICATION.md).
