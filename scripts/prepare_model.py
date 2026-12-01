from pathlib import Path
import subprocess, sys, tempfile, shutil
root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp)
    def run(component, *args):
        subprocess.run([sys.executable, str(root/'src/components'/component/(component+'.py')), *map(str,args)], check=True, cwd=root)
    dest = root/'approved_model'
    if dest.exists(): shutil.rmtree(dest)
    run('prep','--input_data',root/'data/sample.csv','--train_data',p/'train','--test_data',p/'test')
    run('train','--training_data',p/'train','--model_output',p/'model')
    run('eval','--model_input',p/'model','--test_data',p/'test','--evaluation_output',p/'metrics','--approved_model',dest,'--min_accuracy',.85)
