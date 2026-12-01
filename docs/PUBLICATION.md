# GitHub publication provenance

Unpacked from azureml-pipeline-rc3-student-docker-validated.zip, SHA-256:

`27e4f8072cbead8755ac3a9fc103249e5733bb362b68889207d7634016461992`

The scaffold is placed directly at repository root. README.md was rewritten for mid-career MLOps, LLMOps and DevOps engineers; USAGE_GUIDE.md was added. The original README is retained at docs/archive/RC3_README.md. Student exercises remain available.

Both Azure workflows are manual-only and target azure-lab, preventing publication from automatically submitting Azure training. Environment protections and OIDC federation are external configuration steps. No cloud workflow was dispatched during publication.

The ignore list now includes .env.local, student-results/ and cdktf.out/. Application code, Dockerfile, model components and historical execution logs are unchanged. No generated model, virtual environment or container image is committed. Cloud and production/security gates remain pending.

DOCKER_VALIDATION.md records the November 28 Docker run. Older validation records remain historical; their blocked Docker status is superseded by that report. Documentation and workflow configuration changes made for publication do not constitute new cloud validation.

## Publication checks

- PASS: 36 unchanged source/evidence files match the validated ZIP; the original README is archived unchanged.
- PASS: root documentation links, manual-only workflow triggers, OIDC permissions, azure-lab environment selection and Bash syntax.
- PASS: limited credential-pattern scan and Git whitespace checks. This is not a full security audit.
- NOT RUN: a fresh Docker smoke-test attempt could not start because Docker was unreachable; see publication-test-attempt.log. The November 28 passing results are retained as historical evidence, not represented as a new run.
- Git attributes enforce LF for portable scripts and preserve raw log bytes.
