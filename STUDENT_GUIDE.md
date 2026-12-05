# Azure ML Pipeline RC3 — student usage guide

Start with the repository [README](README.md) for scope and quick start, then use this guide for the labs. The original runbook is kept as [docs/archive/RC3_README.md](docs/archive/RC3_README.md). This is an Iris classification learning project, not a payments model or a production-certified platform.

## Validation status — read first

The original `docs/VALIDATION.md`, `docs/smoke.log` and `docs/docker-smoke.log` are preserved unchanged. They record three local tests passing in 14.93 seconds on Python 3.13.5, with 88.89% accuracy against an 85% acceptance threshold. These are historical results, not a new run on your computer.

**Docker application build/run: PASS (re-run on Python 3.12, 2026-12-05; first passed 2026-11-28 on 3.13). Cloud deployment: PENDING.** See [current Docker evidence](DOCKER_VALIDATION.md). Three smoke tests were rerun in Python 3.13.18 and passed in 29.94 seconds; model preparation passed with 88.89% accuracy. The application image built successfully, and live HTTP checks plus UID 10001 verification passed. The test container was removed. Original README and docs/VALIDATION.md retain their historical blocked status for traceability; this report supersedes that Docker status only.
Local telemetry validation used a small OTLP HTTP receiver, not Azure Monitor or a deployed Collector. YAML parsing is not cloud schema validation. Azure ML, ACR, AKS, Azure Monitor, vulnerability scanning and dependency freshness remain unverified. Python 3.12 is used everywhere since 2026-12-05 (see [DOCKER_VALIDATION.md](DOCKER_VALIDATION.md)); earlier evidence was recorded on 3.13.

## 1. Choose your environment

Use Python 3.12 with virtual-environment support, network access to install the pinned dependencies, and Bash for the third smoke test. The Dockerfile, the Azure environment YAML and this guide all target Python 3.12; results recorded on 3.13 are historical. No Azure account is needed for the local lessons.

### Windows with WSL 2 — recommended on this workstation

In PowerShell, check your distribution and enter Ubuntu:

```powershell
wsl --list --verbose
wsl -d Ubuntu
```

Then follow the Linux instructions below inside Ubuntu. Extract the student ZIP into a folder you own, preferably under your Linux home directory. Work from the extracted `azureml-pipeline-rc3` folder. Windows drives appear under `/mnt/c`; quote paths containing spaces. Use a Linux virtual environment for this route; do not reuse a Windows `.venv`.

For Docker lessons, enable Docker Desktop's WSL integration for Ubuntu, then check `docker version` inside Ubuntu. A running docker-desktop distribution alone does not prove that integration works.

### Linux / Ubuntu within WSL

Open a terminal in the extracted scaffold root (the folder containing `requirements-dev.txt`):

```bash
pwd
python3.12 --version
bash --version
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip check
mkdir -p student-results
```

If `python3.12` or venv support is missing, install an approved Python 3.12 distribution with venv support first; your Ubuntu release's default Python may differ. Do not modify system Python or use sudo pip. Keep the pinned requirements for this lab.

### Native Windows alternative

Install Python 3.12 and Git for Windows. The third test calls `bash -n` through Python, so native Windows Python needs a working Windows Bash executable on PATH, such as Git for Windows Bash. Merely installing WSL does not guarantee that this subprocess will work correctly. Prefer the complete WSL route above if uncertain.

In PowerShell at the scaffold root:

```powershell
py -3.12 --version
bash --version
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
New-Item -ItemType Directory -Force student-results
```

Activation is unnecessary with these explicit executable paths. For the following Python commands, native Windows users replace `python` with `.\.venv\Scripts\python.exe`. Do not alternate between Windows and Linux Python in one environment.

## 2. Understand the scaffold

`data/sample.csv` feeds `src/components/prep`, then `train`, then `eval`. Evaluation copies only an accepted model to an approved output. `scripts/prepare_model.py` generates `approved_model/model.joblib` for Docker and replaces any previous `approved_model` directory. Only load trusted joblib artifacts.

`src/inference` provides health, readiness and prediction endpoints. `tests/test_smoke.py` contains the three local checks. `.github/workflows` contains training and deployment workflows; `src/pipeline/pipeline.yml` orchestrates Azure ML. Deployment manifests and `observability/collector.yaml` are examples requiring environment-specific review.

## 3. Run three smoke tests

Run from the scaffold root with the chosen environment. Each command must exit zero; any failure means stop and investigate.

```bash
python -m pytest -q -s tests/test_smoke.py::test_training_gate
python -m pytest -q -s tests/test_smoke.py::test_inference
python -m pytest -q -s tests/test_smoke.py::test_telemetry_and_yaml
```

| Test | Expected evidence | What it does not prove |
|---|---|---|
| Training gate | Approved model exists at 85%; 100% threshold rejects it | Azure job execution or model registration |
| Inference | Health/readiness succeed; Iris input predicts class 0; invalid shape returns 422 | A running Docker container or cloud endpoint |
| Telemetry and YAML | OTLP score_request span received; no span attributes; YAML, OIDC permissions and Bash syntax checks pass | Complete PII auditing, Azure identity trust, or deployed telemetry |

Capture a combined result without overwriting the historical logs:

```bash
set -o pipefail
python -m pytest -q -s tests 2>&1 | tee student-results/local-smoke.log
```

PowerShell equivalent:

```powershell
.\.venv\Scripts\python.exe -m pytest -q -s tests 2>&1 | Tee-Object student-results/local-smoke.log
if ($LASTEXITCODE -ne 0) { throw 'Local smoke tests failed' }
```

Expected summary: `3 passed`; duration can differ. Record your date, OS, Python version and exit status. Do not mark a skipped or unexecuted test as passed.

## 4. Docker lesson — validated here; reproduce on your machine

Use Linux containers. On Ubuntu WSL with Docker integration, you can run `bash scripts/validate_with_docker.sh` from the scaffold root. This helper uses a Python 3.12 container for dependencies, the three tests and model preparation, then Ubuntu's Python 3 standard library for Docker orchestration. It writes new logs to student-results. It replaces any previous approved_model directory. The helper assembles the commands executed during validation; it was run end to end on 2026-12-05 (see DOCKER_VALIDATION.md). No system Python installation is needed beyond Ubuntu's existing Python 3.

Alternatively, with a working Python 3.12 environment, use the original workflow below. First verify both client and server are reachable:

```bash
docker version
python scripts/docker_smoke.py
```

The script prepares a fresh approved model, builds `iris-inference:rc3-smoke`, starts a container on a random loopback port, tests readiness, health, prediction and invalid-input rejection, then prints logs and removes its test container. The image remains. Success requires exit zero and `Docker smoke PASS`. Capture output under `student-results/docker-smoke.log` using the same logging pattern as above and retain the exit status.

To inspect the service manually:

```bash
python scripts/prepare_model.py
docker build -t iris-inference:rc3 .
docker run --rm --name iris-student -p 127.0.0.1:5001:5001 iris-inference:rc3
```

In a second Linux terminal:

```bash
curl --fail http://127.0.0.1:5001/healthz
curl --fail http://127.0.0.1:5001/readyz
curl --fail -H 'Content-Type: application/json' -d '{"input_data":[[5.1,3.5,1.4,0.2]]}' http://127.0.0.1:5001/predict
```

Expected prediction: `{"predictions":[0]}`. PowerShell users can use `Invoke-RestMethod` with the same URL, `-Method Post`, `-ContentType 'application/json'` and `-Body '{"input_data":[[5.1,3.5,1.4,0.2]]}'`. Bind only to loopback for this lab.

## 5. Optional Azure lesson — cloud validation pending

Use an instructor-approved non-production subscription, budget and existing private Azure ML workspace. This ZIP does not provision a secure Azure landing zone. Arrange approved networking, managed identities, least-privilege roles and a compute cluster named `cpu-cluster` (or update the pipeline). Public exposure requires explicit approval. The supplied online endpoint YAML does not explicitly disable public network access; do not deploy it unchanged in a regulated environment.

Authenticate interactively with `az login`, select the intended subscription using `az account set --subscription YOUR_SUBSCRIPTION_ID`, and confirm it with `az account show`. Install the ML extension with `az extension add --name ml`. Replace uppercase example values before running commands:

```bash
az configure --defaults group=YOUR_LAB_RESOURCE_GROUP workspace=YOUR_LAB_WORKSPACE
az ml environment create --file environments/train-env.yml
az ml job create --file src/pipeline/pipeline.yml --stream
```

These commands create cloud resources/jobs and can incur charges. Confirm the job reaches Completed and inspect its evaluation metrics and approved_model output. The training workflow shows how to register that output using an explicit model version; never promote training output that bypassed evaluation.

For endpoint deployment, review `environments/infer-env.yml` and both managed-online YAML files with your instructor. Set a unique endpoint name consistently, an explicit approved model version, private networking and appropriate identity access. Create the inference environment, endpoint and deployment only after review, test the deployment, and route traffic only after validation. Follow the [official managed endpoint guide](https://learn.microsoft.com/en-us/azure/machine-learning/how-to-deploy-online-endpoints) for the current procedure. This guide does not certify the supplied cloud schemas.

For CI, configure repository-and-branch/environment-scoped OIDC federation and the identifiers referenced by the existing workflows: AZURE_CLIENT_ID, AZURE_TENANT_ID, AZURE_SUBSCRIPTION_ID, AZURE_RESOURCE_GROUP and AZURE_ML_WORKSPACE. Use no client secrets. Both workflows now require manual dispatch and target the azure-lab GitHub environment. Configure its protections and exact environment-scoped OIDC trust before use. See USAGE_GUIDE.md for the current repository workflow.

ACR/AKS are advanced optional exercises: push only a validated image to an approved private registry, reference its digest, grant the cluster identity pull permission, and review the Service and Deployment before applying them. The collector example uses debug output; it is not an Azure Monitor exporter. Use OTel instrumentation, approved exporters and redaction; never include card data, credentials or personal data in lab inputs or telemetry.

References: [Azure ML job CLI](https://learn.microsoft.com/en-us/cli/azure/ml/job) and [endpoint CLI](https://learn.microsoft.com/en-us/cli/azure/ml/online-endpoint).

## 6. Troubleshooting

| Symptom | Action |
|---|---|
| Python missing or Microsoft Store alias opens | Use installed Python 3.12; on Windows use `py -3.12`; inside WSL use Linux `python3.12` |
| venv creation fails | Install matching venv support; create a new environment in a writable folder |
| Dependency installation fails | Check proxy/network and Python version; retain the error log; do not silently unpin packages |
| Third smoke test cannot find Bash | Run the entire setup/test sequence inside Ubuntu WSL, or configure native Git Bash for native Windows Python |
| Docker client works but server fails | Start Docker Desktop, check Linux containers, selected Docker context and Ubuntu WSL integration |
| Container build cannot find approved model | Run prepare_model.py and inspect its evaluation output; never copy a rejected model |
| Port 5001 is busy | Stop your prior lab container or choose another host port; the automated test uses a random port |
| Readiness fails | Inspect container logs and trusted model availability; allow startup to complete |
| Azure authorization/compute failure | Check account/workspace, scoped role, private-network access, quota and cpu-cluster availability |
| Telemetry test passes but Grafana is empty | The test uses its own local receiver; provision the real Collector, exporter and Grafana data source separately |

The repository ignores both `.env` and `.env.local`; never commit either file or resolved secrets. Original validation evidence is preserved for traceability.

## 7. Cleanup

Stop the manual container with Ctrl+C or `docker stop iris-student`. Remove only the lab images you created:

```bash
docker image rm iris-inference:rc3-smoke iris-inference:rc3 iris-inference:rc3-student-validation
```

Missing images are harmless; do not run a system-wide prune. Keep student-results and original docs as evidence. After confirming the extracted project location, remove only its generated approved_model and .venv folders if no longer needed. Leave source data and original evidence intact.

For Azure, confirm subscription, resource group and workspace before deleting anything. Use `az ml job cancel --name YOUR_LAB_JOB` for a still-running lab job. Delete only your dedicated lab endpoint with `az ml online-endpoint delete --name YOUR_LAB_ENDPOINT`; this removes its deployments too. Follow the confirmation prompt. Remove your lab-only AKS workload in its verified namespace, and review compute, registry images, model versions, storage and monitoring costs with the instructor. Do not delete a shared resource group or cluster. Verify cleanup in Azure; logging out does not stop billing.

## 8. Exercises and completion checklist

1. Draw the prep → train → evaluation → approved model path and identify where promotion stops on failure.
2. Run the three tests separately. Explain why the 100% threshold rejection is a successful test.
3. Send malformed prediction input and explain the 422 response without weakening validation.
4. Complete the Docker test and record image ID, date, environment, exit status and logs.
5. Explain why a received local span does not prove Azure Monitor integration. Propose a redacted trace field and its privacy review.
6. Review the OIDC workflow: identify trust constraints, least-privilege scope, production protection and remaining mutable action/image references.
7. Optional: run an approved cloud job, record its ID/status and model version, then provide cleanup evidence.

Submit your logs and a short report distinguishing historical results, your new local results, Docker results and cloud results. Mark unexecuted steps PENDING. Completion of local lessons does not authorize production promotion.
