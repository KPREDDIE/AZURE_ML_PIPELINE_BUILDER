# RC3 validation — 2026-11-28

| Case | Result | Evidence |
|---|---|---|
| Training and evaluation gate | PASS | 88.89% accuracy; 85% gate accepted; 100% gate rejected |
| Local inference | PASS | FastAPI test client, approved artifact, health/readiness/prediction/invalid input |
| Telemetry and config | PASS | OTLP HTTP protobuf trace received, YAML parse, OIDC and bash syntax checks |
| Actual Docker build/run | BLOCKED | Docker CLI missing; no socket; see docker-smoke.log |
| Model preparation script | PASS | Approved model generated locally |

`python -m pytest -q -s tests`: 3 passed in 14.93s. Python 3.13.5. See smoke.log. Docker target changed to Python 3.13 to align with local runtime, but image build and dependency installation inside it remain untested. Local telemetry receiver is not a deployed collector. YAML parsing is not Azure or Kubernetes schema validation. No cloud deployment, upstream version verification, vulnerability scan or GitHub push performed. RC3 is a local-development candidate only.
