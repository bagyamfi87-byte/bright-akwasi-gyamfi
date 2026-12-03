"""Single-command replication: python run_all.py (full 5,000-draw inference)."""
import os,sys,subprocess,argparse
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--quick',action='store_true',help='Run 100-draw smoke checks; not publication inference')
p.add_argument('--replications',type=int,default=5000,help='Full published analyses use 5000')
a=p.parse_args()
root=Path(__file__).resolve().parent
env=dict(os.environ)
env['OPENBLAS_NUM_THREADS']='1'
env['OMP_NUM_THREADS']='1'
env['JAPAN_BOOTSTRAP_REPS']=str(100 if a.quick else a.replications)
for script in ('reproduce_compliance.py','reproduce_multiplicity.py','reproduce_pooled_h5.py'):
 print('RUN',script,flush=True)
 subprocess.run([sys.executable,str(root/'scripts'/script)],check=True,env=env,cwd=root)
print('COMPLETE. Reproduced output CSVs are under reproduced_outputs/.',flush=True)
