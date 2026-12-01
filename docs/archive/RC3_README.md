# Azure ML Pipeline Starter RC3 — DevOps runbook

Local reference implementation, not production certified. Validation date: 2026-11-28.

## Architecture
CSV → prep → train → evaluation gate (85%) → approved model → Azure ML registry / Docker → ACR → AKS. Inference spans → OTLP HTTP receiver. Azure Monitor integration is a separate cloud gate.

## Prerequisites
Python 3.13, Git, Docker Desktop/Engine (Linux containers), and internet access for dependencies. For cloud deployment: Azure CLI with ML extension, Azure ML workspace, CPU compute cluster `cpu-cluster`, ACR, AKS and scoped identities. Existing pins were locally tested, not verified as latest upstream versions.

## Local setup (Windows PowerShell)
```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q -s tests
docker version
.\.venv\Scripts\python.exe scripts/docker_smoke.py
```

## Linux/macOS
```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
make smoke
make docker-smoke
```
The Docker script checks server connectivity, generates a fresh approved model, builds `iris-inference:rc3-smoke`, starts a non-root container on a random loopback port, checks health/readiness/prediction and invalid input rejection, prints logs and removes the container. The image remains for inspection. A nonzero exit is a failure; do not promote.

## Manual container run
```bash
python scripts/prepare_model.py
docker build -t iris-inference:rc3 .
docker run --rm -p 127.0.0.1:5001:5001 iris-inference:rc3
```
In another terminal: `curl http://localhost:5001/healthz` and `curl http://localhost:5001/readyz`. POST JSON `{"input_data":[[5.1,3.5,1.4,0.2]]}` to `/predict`; expected `{"predictions":[0]}`. Only load trusted joblib artifacts.

## Azure ML / GitHub Actions
Configure federated identity for the repository/branch and production environment, least-privilege Azure RBAC, and GitHub secrets AZURE_CLIENT_ID, AZURE_TENANT_ID, AZURE_SUBSCRIPTION_ID, AZURE_RESOURCE_GROUP, AZURE_ML_WORKSPACE. Configure production environment approvals. Provision workspace and compute before running workflows. Set Azure CLI defaults and install `az extension add -n ml`. Run `az ml environment create -f environments/train-env.yml` then `az ml job create -f src/pipeline/pipeline.yml --stream`. Training workflow registers the approved output after successful job completion; deploy workflow requires explicit registered model version. Replace endpoint name with a unique name consistently. Validate deployment before routing traffic. Cloud execution and schemas have not been verified.

## ACR / AKS
Set registry and cluster names to your own values. `az acr login -n <registry>`; tag and push the tested image to `<registry>.azurecr.io/iris-inference:rc3`. Grant AKS kubelet identity pull permission. Replace placeholder image in deployment/aks/deployment.yaml with the pushed image digest. Configure kubectl context using `az aks get-credentials`, then `kubectl apply -f deployment/aks/` and `kubectl rollout status deployment/iris-inference`. Deploy a reachable collector service named otel-collector or update the endpoint. The supplied collector YAML is a debug example, not an Azure Monitor export configuration.

## Cleanup
Stop manual containers with Ctrl+C; remove smoke image with `docker image rm iris-inference:rc3-smoke`. Delete generated approved_model directory if no longer needed. Delete lab AKS manifests and Azure ML endpoint when finished to avoid charges; do not delete shared resources.

## Release gates
See docs/VALIDATION.md and both execution logs. Local 3/3 passed; actual Docker execution blocked in this runtime. Live Azure, ACR, AKS, Azure Monitor, MLflow, SBOM/vulnerability scans, action SHA and base-image digest pinning remain pending. Python 3.12 Azure environments are not tested here. Do not promote to production until all applicable gates pass.
