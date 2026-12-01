"""Build and exercise actual Docker container; fail if Docker is inaccessible."""
import json, subprocess, sys, time, uuid, urllib.request, urllib.error
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def docker(*args):
    return subprocess.check_output(['docker',*args],cwd=root,text=True).strip()
def request(port,path,data=None):
    req=urllib.request.Request(f'http://127.0.0.1:{port}{path}',data=None if data is None else json.dumps(data).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=3) as r: return json.load(r)
def main():
    print(docker('version','--format','{{.Server.Version}}'))
    subprocess.run([sys.executable,str(root/'scripts/prepare_model.py')],check=True)
    tag='iris-inference:rc3-smoke'; name='iris-smoke-'+uuid.uuid4().hex[:10]
    subprocess.run(['docker','build','-t',tag,'.'],cwd=root,check=True)
    try:
        docker('run','-d','--name',name,'-p','127.0.0.1::5001',tag)
        port=docker('port',name,'5001/tcp').splitlines()[0].rsplit(':',1)[1]
        for _ in range(60):
            try:
                if request(port,'/readyz')['status']=='ready': break
            except (OSError, ValueError): pass
            time.sleep(1)
        else: raise RuntimeError('Container readiness timed out')
        assert request(port,'/healthz')['status']=='ok'
        assert request(port,'/predict',{'input_data':[[5.1,3.5,1.4,.2]]})=={'predictions':[0]}
        try: request(port,'/predict',{'input_data':[[1,2]]})
        except urllib.error.HTTPError as e: assert e.code==422
        else: raise AssertionError('Invalid input accepted')
        print('Docker smoke PASS')
    finally:
        subprocess.run(['docker','logs',name],check=False)
        subprocess.run(['docker','rm','-f',name],check=False)
if __name__=='__main__': main()
