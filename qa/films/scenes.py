"python3 qa/films/scenes.py out.jpg 13,15 penalty,appeal: pictures of every such event, one row each"
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(ROOT); sys.path[:0] = [ROOT, ROOT + "/scripts"]
import sys, os, json, glob, shutil
import make
from engine import films, reel
from PIL import Image, ImageDraw
out,kinds=sys.argv[1],sys.argv[3].split(','); rows=[]
for key in sys.argv[2].split(','):
    key=os.path.basename(glob.glob(f'matches/{int(key):03}-*')[0]); S=json.load(open(f'matches/{key}/script.json')); E=S['events']; T=[]
    for i,e in enumerate(E):
        if e['type'] in kinds or e.get('act')=='screen':
            if e['type']=='penalty': g=next(q['t'] for q in E if q['t']>e['t'] and q['type'] in ('goal','penalty missed')); a,b=e['t']-1.9,g+0.5; n=15
            else: a,b,n=e['t']-1.2,e['t']+4,5
            T.append([a+(b-a)*j/(n-1) for j in range(n)])
    d='/tmp/pen/'+key; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
    F=make.stills(films.parse(key), sorted(t for r in T for t in r), d)
    L=sorted(glob.glob(d+'/stills/*.jpg')); i=0
    fl=sorted(t for r in T for t in r); im=dict(zip(fl,L))
    for r in T:
        for h in range(0,len(r),5): rows.append([(key[:3],t,im[t]) for t in r[h:h+5]])
W=480; H=Image.new('RGB',(W*5,270*len(rows)))
for i,r in enumerate(rows):
    for j,(k,t,f) in enumerate(r):
        m=Image.open(f).convert('RGB').resize((W,270)); ImageDraw.Draw(m).text((W-70,4),f'{k} {t:.1f}',fill=(255,255,0)); H.paste(m,(j*W,i*270))
H.save(out,quality=88); print(len(rows))
