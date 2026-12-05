# Training resources

> **Link status (2026-12-05):** compiled in a network-restricted sandbox. Nothing here was fetched live.
> **found** = seen in search results; **well-known** = not rechecked. Run
> `python scripts/check_links.py RESOURCES.md` from a normal connection before sharing.

| Topic | Resource | Why it matters | Status |
|---|---|---|---|
| Azure ML CLI v2 | [az ml reference](https://learn.microsoft.com/en-us/cli/azure/ml) | Commands used in the workflows | found |
| Azure ML | [Managed online deployment YAML](https://learn.microsoft.com/en-us/azure/machine-learning/reference-yaml-deployment-managed-online) | Fields in `deployment/` | found |
| Azure ML | [Pipelines with components](https://learn.microsoft.com/en-us/azure/machine-learning/how-to-create-component-pipelines-ui?view=azureml-api-2) | v2 components vs classic | found |
| Azure ML | [azureml-examples](https://github.com/Azure/azureml-examples) | Official CLI v2 samples | well-known |
| Azure MLOps | [MLOps v2 accelerator](https://github.com/Azure/mlops-v2) | Reference architecture | well-known |
| CI identity | [GitHub OIDC in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure) | Federated credential; **check the current subject-claim format** | found |
| CI identity | [azure/login](https://github.com/Azure/login) | Action inputs and versions | well-known |
| CI identity | [Entra workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust) | Creating the trust | well-known |
| AKS / ACR | [AKS-ACR integration](https://learn.microsoft.com/azure/aks/cluster-container-registry-integration) | AcrPull for the kubelet identity | found |
| Serving | [FastAPI in Docker](https://fastapi.tiangolo.com/deployment/docker/) | One uvicorn process per container | found |
| Containers | [Docker build best practices](https://docs.docker.com/build/building/best-practices/) | Multi-stage, USER, .dockerignore | found |
| Observability | [OpenTelemetry Python](https://opentelemetry.io/docs/languages/python/) | SDK and OTLP exporters | well-known |
| Observability | [Collector configuration](https://opentelemetry.io/docs/collector/configuration/) | Replace the debug exporter | well-known |
| ML security | [scikit-learn model persistence](https://scikit-learn.org/stable/model_persistence.html) | joblib/pickle code-execution warning | found |
| ML security | [skops persistence](https://skops.readthedocs.io/en/stable/persistence.html) | Safer artifact format | well-known |
| MLOps | [Google: MLOps CD and automation](https://docs.cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning) | CI/CD/CT maturity levels | found |
| MLOps | [Google: Practitioners Guide to MLOps](https://cloud.google.com/resources/mlops-whitepaper) | Longer treatment | found |
