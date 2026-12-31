"""Resume isolated local batch without touching other projects. Technical PASS only, visual QA separate."""
import os,sys,subprocess,json,fcntl,concurrent.futures
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[2]; OUT=ROOT/'out'/'what-if'; LOG=OUT/'logs';LOG.mkdir(parents=True,exist_ok=True)
os.environ.update(HF_HUB_DISABLE_XET='1',OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2')
lock=open(OUT/'queue.lock','w')
try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
except BlockingIOError:sys.exit('same queue already active')
def one(id):
    w=OUT/id;r=OUT/'release'/id
    t=w/'test.json'
    if t.exists() and json.loads(t.read_text()).get('status')=='TECH_PASS' and all((r/(id+x)).exists() for x in ('.mp4','.srt','.jpg','.json')):
        return id,'already PASS'
    with open(LOG/f'{id}.render.log','a') as f:
        f.write(datetime.now(timezone.utc).isoformat()+'\n');f.flush()
        code=subprocess.run([str(ROOT/'.venv/bin/python'),str(ROOT/'what-if/production/render.py'),id,'--jobs','2'],stdout=f,stderr=subprocess.STDOUT).returncode
    return id,'TECH_PASS' if code==0 else 'HOLD'
if __name__=='__main__':
    ids=sys.argv[1:] or [f'NQ{n:02d}' for n in range(1,51)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as p:
        for fut in concurrent.futures.as_completed([p.submit(one,id) for id in ids]):
            print(*fut.result(),flush=True)
