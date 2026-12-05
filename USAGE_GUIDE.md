# Usage guide for MLOps, LLMOps and DevOps engineers

This guide assumes familiarity with Git, CI/CD, containers and cloud identity. It covers operating this reference implementation, interpreting evidence and preparing a controlled Azure handoff. The workload is an Iris classifier; LLM-specific capabilities remain extension work.

## 1. Choose a consistent execution environment

Run from the repository root. Use Linux/WSL or native Windows throughout; do not reuse virtual environments between them.

### Windows with Ubuntu WSL 2

From PowerShell:

```powershell
wsl --list --verbose
wsl -d Ubuntu
```

Inside Ubuntu:

```bash
git clone https://github.com/KPREDDIE/AZURE_ML_PIPELINE_BUILDER.git
cd AZURE_ML_PIPELINE_BUILDER
docker version
python3 --version
bash scripts/validate_with_docker.sh
```

Use a writable checkout, preferably under your Linux home folder. Enable Docker Desktop's Ubuntu integration and Linux containers. `docker version` must show a reachable server. The helper uses Python 3.12 inside a temporary container for dependency installation, tests and preparation; Ubuntu's Python 3 standard library orchestrates Docker. No host Python installation beyond Python 3 is needed. It replaces `approved_model/` and writes logs to `student-results/`.

### Linux with Python 3.12 installed locally

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip check
python -m pytest -q -s tests
python scripts/docker_smoke.py
```

Use an approved Python 3.12 installation with venv support. Do not modify system Python or use sudo pip. The original Docker smoke script prepares the model on the host, so it needs those ML dependencies. The WSL helper avoids that host installation.

### Native Windows alternative

Install Python 3.12 and a native Bash executable on PATH, such as Git for Windows Bash. Test 3 invokes `bash -n`; WSL installation alone does not guarantee this works from Windows Python.

```powershell
git clone https://github.com/KPREDDIE/AZURE_ML_PIPELINE_BUILDER.git
Set-Location AZURE_ML_PIPELINE_BUILDER
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
bash --version
.\.venv\Scripts\python.exe -m pytest -q -s tests
if ($LASTEXITCODE -ne 0) { throw 'Smoke tests failed' }
.\.venv\Scripts\python.exe scripts/docker_smoke.py
if ($LASTEXITCODE -ne 0) { throw 'Docker validation failed' }
```

Virtual-environment activation is unnecessary with explicit executable paths. Prefer the complete WSL route if Bash integration is uncertain.

## 2. Interpret the three smoke tests

| Test | Contract | Limits |
|---|---|---|
| test_training_gate | Accepted artifact at 85%; promotion rejected at 100% | No Azure compute or registration |
| test_inference | Health/readiness, prediction and HTTP 422 for malformed input | FastAPI test client, not a running container |
| test_telemetry_and_yaml | Received score_request span, attribute checks, YAML, OIDC permissions and Bash syntax | No cloud schema, trust-policy or full privacy validation |

For an individual check: `python -m pytest -q -s tests/test_smoke.py::test_training_gate`. Substitute the other test names as needed. Native Windows users substitute the virtual-environment Python path.

Preserve fresh evidence separately:

```bash
mkdir -p student-results
set -o pipefail
python -m pytest -q -s tests 2>&1 | tee student-results/local-smoke.log
```

Record commit, runtime, image ID, exit status and date. The Docker check adds actual HTTP service testing and non-root UID verification. Passing these checks does not establish production readiness.

## 3. Build and serve manually

From a Python 3.12 environment with requirements installed:

```bash
python scripts/prepare_model.py
docker build -t iris-inference:rc3 .
docker run --rm --name iris-engineer -p 127.0.0.1:5001:5001 iris-inference:rc3
```

Only load trusted joblib artifacts. In a second Linux terminal:

```bash
curl --fail http://127.0.0.1:5001/healthz
curl --fail http://127.0.0.1:5001/readyz
curl --fail -H 'Content-Type: application/json' \
  -d '{"input_data":[[5.1,3.5,1.4,0.2]]}' \
  http://127.0.0.1:5001/predict
```

Expected prediction: `{"predictions":[0]}`. Send `{"input_data":[[1,2]]}` to verify HTTP 422. In PowerShell use `Invoke-RestMethod -Method Post -ContentType 'application/json' -Body '{"input_data":[[5.1,3.5,1.4,0.2]]}' -Uri http://127.0.0.1:5001/predict`.

Bind to loopback for local use. The container's internal port 5001 does not require public host exposure.

## 4. Optional Azure execution — pending validation

Select an approved non-production subscription, resource group and existing Azure ML workspace. Establish budget, private connectivity, encryption, audit logging, least-privilege identity and compute quota. The pipeline expects `cpu-cluster`; change it if needed.

This repository does not provision a secure landing zone or contain Terraform infrastructure. If adding Terraform, apply your organization's fmt/validate/plan, security and deployment-approval gates.

After reviewing the target environment, replace the example identifiers and run:

```bash
az login
az account set --subscription YOUR_SUBSCRIPTION_ID
az account show
az extension add --name ml
az configure --defaults group=YOUR_LAB_RESOURCE_GROUP workspace=YOUR_LAB_WORKSPACE
az ml environment create --file environments/train-env.yml
az ml job create --file src/pipeline/pipeline.yml --stream
```

Confirm Completed status, evaluation metrics and approved_model output. The training workflow demonstrates registration of that approved output with an explicit version. Cloud YAML specifies Python 3.12: resolve that compatibility gate before promotion. These commands can incur charges.

### GitHub Actions and OIDC

Both workflows use manual dispatch and the `azure-lab` GitHub environment. Configure environment protections before use. Create federation scoped to the exact repository/environment. The environment-based subject is `repo:KPREDDIE/AZURE_ML_PIPELINE_BUILDER:environment:azure-lab`; Azure's token audience is `api://AzureADTokenExchange`. Confirm these against the actual issued token and trust settings.

Configure the identifiers referenced by the workflows as environment secrets:

- AZURE_CLIENT_ID, AZURE_TENANT_ID, AZURE_SUBSCRIPTION_ID
- AZURE_RESOURCE_GROUP, AZURE_ML_WORKSPACE

These identifiers are not long-lived credentials. Never add client secrets, private keys or access keys. Separate identity scope by environment. A YAML environment name alone does not create approval policies.

For deployment, pass an explicitly approved registered model version. Set a unique endpoint name consistently in the workflow and YAML. Review private networking before deployment: the supplied endpoint YAML does not explicitly disable public network access. Public exposure requires approval; do not deploy unchanged into regulated infrastructure.

The deployment workflow creates a deployment but does not test it or route traffic. Validate before rollout. Follow the [managed endpoint guide](https://learn.microsoft.com/en-us/azure/machine-learning/how-to-deploy-online-endpoints) and [job CLI reference](https://learn.microsoft.com/en-us/cli/azure/ml/job).

### ACR, AKS and observability

Replace the placeholder image with a validated digest from an approved registry. Configure cluster identity pull access and review namespace, policies and resources. The supplied Service is ClusterIP; public ingress is a separate approval. Configure a reachable Collector endpoint; the example assumes `otel-collector`.

Keep OpenTelemetry as the instrumentation standard. The Collector configuration is a debug example, not an Azure Monitor exporter. Add Grafana provisioning and alert rules as code when required. Never send card data, credentials or personal data through telemetry.

## 5. Troubleshooting and release gates

| Failure | First checks |
|---|---|
| Docker server unavailable | Desktop running, Linux containers, current context, Ubuntu integration |
| Bash missing in test 3 | Consistent WSL execution or native Git Bash on Windows PATH |
| Requirements missing in preparation container | Docker bind mount points at scaffold root |
| Dependency install failure | Network/proxy, Python version, pinned requirements; retain error logs |
| Missing model in build | Successful preparation and evaluation; never bypass with a rejected artifact |
| Readiness timeout | Container logs, trusted model, dependency match, startup resources |
| Azure authorization failure | Tenant/subscription, environment subject, audience, scoped RBAC |
| Backend traces absent | Collector routing/exporter/identity; local receipt is separate evidence |

Direct package pins are retained, but transitive dependencies and the base-image tag are mutable. The runtime inventory records the validated run. Establish reviewed dependency locking, action SHA and image digest policies before production. Security scanning, full privacy review and cloud integration are separate gates. Keep `.env` and `.env.local` out of Git; use managed/workload identity and approved secret stores.

## 6. Cleanup and engineering handoff

Automated tests remove their containers. Stop manual serving with Ctrl+C or `docker stop iris-engineer`. Remove only unused lab images:

```bash
docker image rm iris-inference:rc3 iris-inference:rc3-smoke iris-inference:rc3-student-validation
```

Missing images are harmless; avoid system-wide prune commands. Preserve logs before removing generated approved_model, .venv or student-results folders inside the verified project directory.

For Azure, verify subscription and workspace first. Cancel only your lab job with `az ml job cancel --name YOUR_LAB_JOB`. Delete a dedicated lab endpoint with `az ml online-endpoint delete --name YOUR_LAB_ENDPOINT`; its deployments are removed too. Review compute, storage, registry, model versions and monitoring costs. Never delete a shared resource group or cluster as lab cleanup.

Hand off the source commit, approved model version, image digest, test evidence, limitations, rollback procedure and cleanup confirmation. Cloud, security and production promotion require separate sign-off.

## 7. LLMOps extension exercise

Design an LLM evaluation gate with a versioned dataset and explicit quality, safety, latency and cost thresholds. Identify model, prompt and retrieval-index versions that move together. Add structured redaction and a human checkpoint for financial actions. Define evidence for promotion and rollback. The classifier implements the delivery pattern, not those LLM-specific features.
