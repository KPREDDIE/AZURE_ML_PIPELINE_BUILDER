"""Validate Docker using a model already prepared with the Python version in the Dockerfile (3.12).

Uses only the standard library, so Ubuntu's Python can orchestrate Docker.
Model preparation and local tests are recorded separately.
"""
import json
import os
import shlex
import subprocess
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def docker(*args):
    return subprocess.check_output(['docker', *args], cwd=ROOT, text=True).strip()


def request(port, path, data=None):
    payload = None if data is None else json.dumps(data).encode()
    req = urllib.request.Request(
        f'http://127.0.0.1:{port}{path}', data=payload,
        headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=5) as response:
        return response.status, json.load(response)


def main():
    assert (ROOT / 'approved_model/model.joblib').is_file()
    print(docker('version'), flush=True)
    tag = 'iris-inference:rc3-student-validation'
    name = 'iris-student-validation-' + uuid.uuid4().hex[:10]
    build_extra = shlex.split(os.environ.get('DOCKER_BUILD_EXTRA', ''))  # proxy/CA options, see validate_with_docker.sh
    subprocess.run(['docker', 'build', *build_extra, '-t', tag, '.'], cwd=ROOT, check=True)
    print('IMAGE:', docker('image', 'inspect', tag, '--format', '{{.Id}}'), flush=True)
    try:
        docker('run', '-d', '--name', name, '-p', '127.0.0.1::5001', tag)
        port = docker('port', name, '5001/tcp').splitlines()[0].rsplit(':', 1)[1]
        for _ in range(60):
            try:
                status, body = request(port, '/readyz')
                if status == 200 and body == {'status': 'ready'}:
                    break
            except (OSError, ValueError):
                pass
            time.sleep(1)
        else:
            raise RuntimeError('Readiness timed out')
        print('PASS readiness: HTTP 200', flush=True)
        assert request(port, '/healthz') == (200, {'status': 'ok'})
        print('PASS health: HTTP 200', flush=True)
        assert request(port, '/predict', {'input_data': [[5.1, 3.5, 1.4, .2]]}) == (200, {'predictions': [0]})
        print('PASS prediction: class 0', flush=True)
        try:
            request(port, '/predict', {'input_data': [[1, 2]]})
        except urllib.error.HTTPError as error:
            assert error.code == 422
        else:
            raise AssertionError('Invalid input accepted')
        print('PASS invalid input: HTTP 422', flush=True)
        assert docker('exec', name, 'id', '-u') == '10001'
        print('PASS non-root user: UID 10001', flush=True)
        print('Docker smoke PASS', flush=True)
    finally:
        subprocess.run(['docker', 'logs', name], check=False)
        subprocess.run(['docker', 'rm', '-f', name], check=False)  # must not mask the original error
        print('Test container removed', flush=True)


if __name__ == '__main__':
    main()
