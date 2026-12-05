"""Guards against version drift between Docker, Azure environments and requirements."""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def _pins(lines):
    return {m.group(1).lower(): m.group(2) for l in lines if (m := re.match(r"\s*-?\s*([A-Za-z0-9_.\-]+)==([^\s#]+)", l))}


def test_python_version_is_consistent():
    docker = re.search(r"FROM python:(\d+\.\d+)", (ROOT / "Dockerfile").read_text()).group(1)
    script = re.search(r"python:(\d+\.\d+)-slim", (ROOT / "scripts/validate_with_docker.sh").read_text()).group(1)
    assert docker == script
    for env in ("train-env", "infer-env"):
        deps = yaml.safe_load((ROOT / f"environments/{env}.yml").read_text())["conda_file"]["dependencies"]
        assert f"python={docker}" in deps, f"{env} must use python={docker}"


def test_env_pins_match_inference_requirements():
    req = _pins((ROOT / "src/inference/requirements.txt").read_text().splitlines())
    for env in ("train-env", "infer-env"):
        text = (ROOT / f"environments/{env}.yml").read_text()
        for name, ver in _pins(text.splitlines()).items():
            if name in req:
                assert req[name] == ver, f"{env}: {name}=={ver} but requirements has {req[name]}"


def test_no_floating_references():
    for env in ("train-env", "infer-env"):
        text = (ROOT / f"environments/{env}.yml").read_text()
        assert ":latest" not in text
    assert "azureml-inference-server-http==" in (ROOT / "environments/infer-env.yml").read_text()
