import os, sys, subprocess, threading, json
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
import pytest, yaml
from opentelemetry.proto.collector.trace.v1.trace_service_pb2 import ExportTraceServiceRequest
ROOT=Path(__file__).resolve().parents[1]
def cmd(*args, ok=True):
    r=subprocess.run([sys.executable,*map(str,args)],cwd=ROOT,capture_output=True,text=True)
    assert (r.returncode==0)==ok, r.stdout+r.stderr
    return r
@pytest.fixture(scope='session')
def trained(tmp_path_factory):
    p=tmp_path_factory.mktemp('ml'); c=ROOT/'src/components'
    cmd(c/'prep/prep.py','--input_data',ROOT/'data/sample.csv','--train_data',p/'train','--test_data',p/'test')
    cmd(c/'train/train.py','--training_data',p/'train','--model_output',p/'model')
    evaluate(p,.85,p/'approved')
    return p

def evaluate(p,threshold,out,ok=True):
    return cmd(ROOT/'src/components/eval/eval.py','--model_input',p/'model','--test_data',p/'test','--evaluation_output',p/'metrics','--approved_model',out,'--min_accuracy',threshold,ok=ok)
def test_training_gate(trained):
    p=trained; evaluate(p,.85,p/'approved'); assert (p/'approved/model.joblib').exists(); print('Accuracy:',json.loads((p/'metrics/metrics.json').read_text())['accuracy']); evaluate(p,1.0,p/'rejected',False); assert not (p/'rejected/model.joblib').exists()
def test_inference(trained):
    code='''from fastapi.testclient import TestClient
from app import app
with TestClient(app) as c:
 assert c.get('/healthz').status_code==200
 assert c.get('/readyz').status_code==200
 assert c.post('/predict',json={'input_data':[[5.1,3.5,1.4,.2]]}).json()=={'predictions':[0]}
 assert c.post('/predict',json={'input_data':[[1,2]]}).status_code==422
'''
    env=dict(os.environ,PYTHONPATH=str(ROOT/'src/inference'),AZUREML_MODEL_DIR=str(trained/'approved')); subprocess.run([sys.executable,'-c',code],env=env,check=True)
def test_telemetry_and_yaml(trained):
    received=[]
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            received.append(ExportTraceServiceRequest.FromString(self.rfile.read(int(self.headers['Content-Length'])))); self.send_response(200); self.end_headers()
    server=HTTPServer(('127.0.0.1',0),Handler); t=threading.Thread(target=server.serve_forever,daemon=True); t.start()
    try:
        env=dict(os.environ,PYTHONPATH=str(ROOT/'src/inference'),AZUREML_MODEL_DIR=str(trained/'approved'),OTEL_EXPORTER_OTLP_TRACES_ENDPOINT=f'http://127.0.0.1:{server.server_port}/v1/traces'); subprocess.run([sys.executable,'-c',"import score; score.init(); score.run('{\"input_data\":[[5.1,3.5,1.4,0.2]]}'); assert score.provider.force_flush()"],env=env,check=True)
        spans=[s for r in received for rs in r.resource_spans for ss in rs.scope_spans for s in ss.spans]; assert any(s.name=='score_request' for s in spans); assert all(not s.attributes for s in spans)
    finally: server.shutdown(); server.server_close()
    for f in ROOT.rglob('*.y*ml'): assert yaml.safe_load(f.read_text()) is not None, f
    for f in (ROOT/'.github/workflows').glob('*.yml'): assert yaml.safe_load(f.read_text())['permissions']['id-token']=='write'
    for f in (ROOT/'.github/workflows').glob('*.yml'):
        for job in yaml.safe_load(f.read_text())['jobs'].values():
            for step in job['steps']:
                if 'run' in step: assert subprocess.run(['bash','-n'],input=step['run'].replace('${{ secrets.AZURE_RESOURCE_GROUP }}','group').replace('${{ secrets.AZURE_ML_WORKSPACE }}','workspace'),text=True).returncode==0
