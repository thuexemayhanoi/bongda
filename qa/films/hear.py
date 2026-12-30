"python3 qa/films/hear.py 13=film.mp4: listens to four lines with foreign names out of a finished film"
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(ROOT); sys.path[:0] = [ROOT, ROOT + "/scripts"]
import sys,json,glob,re,subprocess,random
import voice as V
ear=V.Ear(); say=json.load(open('shootouts/say.json'))|json.load(open('films/say.json'))
for a in sys.argv[1:]:
    n,f=a.split('=',1); S=json.load(open(glob.glob(f'matches/{int(n):03}-*/script.json')[0]))
    L=[l for l in S['lines'] if sum(bool(re.search(rf'\b{re.escape(q)}\b',l['text'])) for q in say)>=1]; random.seed(3)
    print('==',f.split('/')[-1])
    for l in sorted(random.sample(L,min(4,len(L))),key=lambda l:l['start']):
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(l['start']),'-t',str(l['end']-l['start']+.4),'-i',f,'-ac','1','-ar','24000','/tmp/nghe.wav']); print(' ',l['text'][:110],'||',ear('/tmp/nghe.wav')[:120])
